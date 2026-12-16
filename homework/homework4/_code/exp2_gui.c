/*
 * gui.c - freeglut 窗口：一个跟着 MPU6050 转的立方体
 */
#ifndef _POSIX_C_SOURCE
#define _POSIX_C_SOURCE 200809L
#endif

#include "gui.h"

#include <math.h>
#include <pthread.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef GUI_HAVE_OPENGL
#  if defined(__has_include)
#    if __has_include(<GL/freeglut.h>)
#      include <GL/freeglut.h>
#    elif __has_include(<GL/glut.h>)
#      include <GL/glut.h>
#    endif
#  else
#    include <GL/freeglut.h>
#  endif
#  include <GL/glu.h>
#endif

/* ======================== 线程间共享的姿态快照 ======================== */

static pthread_mutex_t       g_lock = PTHREAD_MUTEX_INITIALIZER;
static gui_attitude_t        g_snap;            /* 最新一帧，受 g_lock 保护 */
static unsigned long long    g_snap_seq;        /* 发布计数，只增不减 */
static volatile sig_atomic_t g_stop_req;        /* 请求退出窗口 */
static volatile sig_atomic_t g_window_open;     /* 窗口是否已经开出来 */
static void                (*g_exit_hook)(void);

void gui_publish(const gui_attitude_t *att)
{
    if (att == NULL)
        return;

    pthread_mutex_lock(&g_lock);
    g_snap = *att;
    g_snap.seq = ++g_snap_seq;
    pthread_mutex_unlock(&g_lock);
}

void gui_set_exit_hook(void (*fn)(void))
{
    g_exit_hook = fn;
}

void gui_stop(void)
{
    g_stop_req = 1;
}

int gui_is_open(void)
{
    return g_window_open != 0;
}

int gui_supported(void)
{
#ifdef GUI_HAVE_OPENGL
    return 1;
#else
    return 0;
#endif
}

#ifdef GUI_HAVE_OPENGL

/* ============================== 常量 ============================== */

#define TIMER_MS    16          /* 定时器周期 ≈ 62 fps */
#define TITLE_DIV   12          /* 约 5Hz 刷一次窗口标题 */

static volatile sig_atomic_t g_hook_fired;

#define DEG2RAD 0.01745329251994330f

/* 立方体尺寸：长 90 x 宽 60 x 厚 8 */
#define CUBE_L 0.90f
#define CUBE_W 0.60f
#define CUBE_H 0.16f

#define GRID_HALF   2.0f        /* 网格半径（世界单位） */
#define GRID_STEP   0.25f       /* 网格间距 */
#define GROUND_Y    -0.45f

/* 立方体 8 个角点：以原点为中心，用机体坐标系描述 */
static const float k_corner[8][3] = {
    { -CUBE_L / 2, -CUBE_W / 2, -CUBE_H / 2 },  /* 0 --- */
    {  CUBE_L / 2, -CUBE_W / 2, -CUBE_H / 2 },  /* 1 +-- */
    {  CUBE_L / 2,  CUBE_W / 2, -CUBE_H / 2 },  /* 2 ++- */
    { -CUBE_L / 2,  CUBE_W / 2, -CUBE_H / 2 },  /* 3 -+- */
    { -CUBE_L / 2, -CUBE_W / 2,  CUBE_H / 2 },  /* 4 --+ */
    {  CUBE_L / 2, -CUBE_W / 2,  CUBE_H / 2 },  /* 5 +-+ */
    {  CUBE_L / 2,  CUBE_W / 2,  CUBE_H / 2 },  /* 6 ++- */
    { -CUBE_L / 2,  CUBE_W / 2,  CUBE_H / 2 },  /* 7 -++ */
};

/* 6 个面：角点按逆时针排列 */
static const int k_face[6][4] = {
    { 4, 5, 6, 7 },     /* +Z */
    { 1, 0, 3, 2 },     /* -Z */
    { 5, 1, 2, 6 },     /* +X */
    { 0, 4, 7, 3 },     /* -X */
    { 3, 7, 6, 2 },     /* +Y */
    { 0, 1, 5, 4 },     /* -Y */
};

/* ============================== 相机 / 窗口状态 ============================== */

typedef struct {
    float azimuth;      /* 视线方位角（度），鼠标左键左右拖动修改 */
    float elevation;    /* 视线俯仰角（度），鼠标左键上下拖动修改 */
    float distance;     /* 相机到原点的距离，滚轮缩放 */
    float fov;          /* 垂直视场角（度） */
    int   show_grid;    /* 是否画地面网格 */
    int   show_axes;    /* 是否画世界坐标轴 */
    int   show_shadow;  /* 是否画地面投影（帮助判断倾斜） */
} view_t;

static view_t             g_view;
static gui_attitude_t     g_att;            /* 最近一帧；invalid 时是单位姿态 */
static int                g_have_att;
static unsigned long long g_last_seq;
static int                g_title_div;      /* 标题降频计数 */
static int                g_mouse_x, g_mouse_y, g_mouse_down;
static int                g_win;

/* ============================== 姿态 → 矩阵 ============================== */

static void take_snapshot(gui_attitude_t *out)
{
    pthread_mutex_lock(&g_lock);
    *out = g_snap;
    pthread_mutex_unlock(&g_lock);
}

static void pose_matrix(const gui_attitude_t *a, float m[16])
{
    float r[3][3];
    int j;

    if (a == NULL || !a->valid) {
        static const float level[16] = {
            1.0f, 0.0f,  0.0f, 0.0f,
            0.0f, 0.0f, -1.0f, 0.0f,
            0.0f, 1.0f,  0.0f, 0.0f,
            0.0f, 0.0f,  0.0f, 1.0f
        };
        memcpy(m, level, sizeof(level));
        return;
    }

    if (a->qw * a->qw + a->qx * a->qx + a->qy * a->qy + a->qz * a->qz > 0.25f) {
        const float w = a->qw, x = a->qx, y = a->qy, z = a->qz;

        r[0][0] = 1.0f - 2.0f * (y * y + z * z);
        r[0][1] = 2.0f * (x * y - w * z);
        r[0][2] = 2.0f * (x * z + w * y);

        r[1][0] = 2.0f * (x * y + w * z);
        r[1][1] = 1.0f - 2.0f * (x * x + z * z);
        r[1][2] = 2.0f * (y * z - w * x);

        r[2][0] = 2.0f * (x * z - w * y);
        r[2][1] = 2.0f * (y * z + w * x);
        r[2][2] = 1.0f - 2.0f * (x * x + y * y);
    } else {
        const float cr = cosf(a->roll  * DEG2RAD), sr = sinf(a->roll  * DEG2RAD);
        const float cp = cosf(a->pitch * DEG2RAD), sp = sinf(a->pitch * DEG2RAD);
        const float cy = cosf(a->yaw   * DEG2RAD), sy = sinf(a->yaw   * DEG2RAD);

        r[0][0] = cy * cp;
        r[0][1] = cy * sp * sr - sy * cr;
        r[0][2] = cy * sp * cr + sy * sr;

        r[1][0] = sy * cp;
        r[1][1] = sy * sp * sr + cy * cr;
        r[1][2] = sy * sp * cr - cy * sr;

        r[2][0] = -sp;
        r[2][1] = cp * sr;
        r[2][2] = cp * cr;
    }

    for (j = 0; j < 3; ++j) {
        m[j * 4 + 0] =  r[0][j];
        m[j * 4 + 1] =  r[2][j];
        m[j * 4 + 2] = -r[1][j];
        m[j * 4 + 3] =  0.0f;
    }
    m[12] = m[13] = m[14] = 0.0f;
    m[15] = 1.0f;
}

/* ============================== 场景元素 ============================== */

static void scene_draw_grid(void)
{
    const int n = (int)lroundf(GRID_HALF / GRID_STEP);
    int i;
    float e;

    glDisable(GL_LIGHTING);
    glLineWidth(1.0f);

    glBegin(GL_LINES);
    for (i = -n; i <= n; ++i) {
        e = (float)i * GRID_STEP;

        if (i == 0)
            continue;

        if (i % 4 == 0)
            glColor3f(0.34f, 0.34f, 0.39f);
        else
            glColor3f(0.22f, 0.22f, 0.26f);

        glVertex3f(e, 0.0f, -GRID_HALF);
        glVertex3f(e, 0.0f,  GRID_HALF);

        glVertex3f(-GRID_HALF, 0.0f, e);
        glVertex3f( GRID_HALF, 0.0f, e);
    }
    glEnd();
}

static void scene_begin_ground(void)
{
    glPushMatrix();
    glTranslatef(0.0f, GROUND_Y, 0.0f);
}

static void scene_end_ground(void)
{
    glPopMatrix();
}

static void scene_draw_axes(void)
{
    glDisable(GL_LIGHTING);
    glLineWidth(2.0f);
    glBegin(GL_LINES);

    glColor3f(0.85f, 0.28f, 0.28f);
    glVertex3f(0.0f, 0.0f, 0.0f);
    glVertex3f(GRID_HALF, 0.0f, 0.0f);

    glColor3f(0.30f, 0.78f, 0.35f);
    glVertex3f(0.0f, 0.0f, 0.0f);
    glVertex3f(0.0f, 0.0f, -GRID_HALF);

    glColor3f(0.35f, 0.50f, 0.95f);
    glVertex3f(0.0f, 0.0f, 0.0f);
    glVertex3f(0.0f, GRID_HALF * 0.6f, 0.0f);
    glEnd();
    glLineWidth(1.0f);
}

static void scene_draw_shadow(const gui_attitude_t *att)
{
    float m[16];
    float v[8][3];
    float cx = 0.0f, cz = 0.0f;
    int i;
    const float grow = 1.12f;

    pose_matrix(att, m);

    for (i = 0; i < 8; ++i) {
        v[i][0] = m[0] * k_corner[i][0] + m[4] * k_corner[i][1] + m[8]  * k_corner[i][2];
        v[i][1] = m[1] * k_corner[i][0] + m[5] * k_corner[i][1] + m[9]  * k_corner[i][2];
        v[i][2] = m[2] * k_corner[i][0] + m[6] * k_corner[i][1] + m[10] * k_corner[i][2];
        cx += v[i][0];
        cz += v[i][2];
    }
    cx /= 8.0f;
    cz /= 8.0f;

    glDisable(GL_LIGHTING);
    glEnable(GL_BLEND);
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    glDepthMask(GL_FALSE);
    glEnable(GL_POLYGON_OFFSET_FILL);
    glPolygonOffset(-1.0f, -1.0f);

    glPushMatrix();
    glTranslatef(0.0f, GROUND_Y + 0.002f, 0.0f);
    glColor4f(0.0f, 0.0f, 0.0f, 0.30f);
    glBegin(GL_QUADS);
    for (i = 0; i < 6; ++i) {
        int k;
        for (k = 0; k < 4; ++k) {
            int idx = k_face[i][k];
            glVertex3f(cx + (v[idx][0] - cx) * grow,
                       0.0f,
                       cz + (v[idx][2] - cz) * grow);
        }
    }
    glEnd();
    glPopMatrix();

    glDisable(GL_POLYGON_OFFSET_FILL);
    glDepthMask(GL_TRUE);
    glDisable(GL_BLEND);
}

/* 立方体本体 */
static void scene_draw_cube(const gui_attitude_t *att)
{
    float m[16];
    static const float tint[3][3] = {
        { 0.30f, 0.52f, 0.92f },    /* 面 0/1 → ±Z：蓝 */
        { 0.86f, 0.30f, 0.28f },    /* 面 2/3 → ±X：红 */
        { 0.32f, 0.74f, 0.36f },    /* 面 4/5 → ±Y：绿 */
    };
    int f, k;

    pose_matrix(att, m);

    glEnable(GL_LIGHTING);
    glEnable(GL_COLOR_MATERIAL);
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE);

    glPushMatrix();
    glMultMatrixf(m);

    for (f = 0; f < 6; ++f) {
        const int *idx = k_face[f];
        float u[3], v[3], n[3], len;
        int axis = f / 2;       /* 0:+Z/-Z 1:+X/-X 2:+Y/-Y */
        int i;

        for (i = 0; i < 3; ++i) {
            u[i] = k_corner[idx[1]][i] - k_corner[idx[0]][i];
            v[i] = k_corner[idx[3]][i] - k_corner[idx[0]][i];
        }
        n[0] = u[1] * v[2] - u[2] * v[1];
        n[1] = u[2] * v[0] - u[0] * v[2];
        n[2] = u[0] * v[1] - u[1] * v[0];
        len = sqrtf(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]);
        if (len > 1e-6f) {
            n[0] /= len; n[1] /= len; n[2] /= len;
        }

        glColor3fv(tint[axis]);
        glBegin(GL_QUADS);
        glNormal3fv(n);
        for (k = 0; k < 4; ++k)
            glVertex3fv(k_corner[idx[k]]);
        glEnd();
    }

    /* 棱线 */
    glDisable(GL_LIGHTING);
    glColor3f(0.10f, 0.10f, 0.13f);
    glLineWidth(1.8f);
    glBegin(GL_LINES);
    for (f = 0; f < 6; ++f)
        for (k = 0; k < 4; ++k) {
            const float *p = k_corner[k_face[f][k]];
            const float *q = k_corner[k_face[f][(k + 1) % 4]];
            glVertex3fv(p);
            glVertex3fv(q);
        }
    glEnd();
    glLineWidth(1.0f);

    glPopMatrix();
}

/* ============================== 一帧 ============================== */

static void scene_render(const view_t *v, const gui_attitude_t *att, int w, int h)
{
    float dist, az, el;
    float ex, ey, ez;

    if (v == NULL || w <= 0 || h <= 0)
        return;

    dist = v->distance;
    az = v->azimuth * DEG2RAD;
    el = v->elevation * DEG2RAD;

    /* 相机位置：az=0 时在 +Y 方向 */
    ex = dist * cosf(el) * sinf(az);
    ey = dist * sinf(el);
    ez = dist * cosf(el) * cosf(az);

    glViewport(0, 0, w, h);

    glClearColor(0.09f, 0.10f, 0.13f, 1.0f);
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);

    glMatrixMode(GL_PROJECTION);
    glLoadIdentity();
    gluPerspective((double)v->fov, (double)w / (double)h, 0.1, 60.0);

    glMatrixMode(GL_MODELVIEW);
    glLoadIdentity();
    gluLookAt(ex, ey, ez, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0);

    /* 主光跟着相机，另加一点冷色补光 */
    {
        const GLfloat l0_pos[4]  = { ex * 0.4f, ey * 0.8f, ez * 0.4f, 0.0f };
        const GLfloat l0_diff[4] = { 0.85f, 0.85f, 0.82f, 1.0f };
        const GLfloat l0_amb[4]  = { 0.22f, 0.22f, 0.24f, 1.0f };
        const GLfloat l1_pos[4]  = { -ex, ey * 0.3f, -ez, 0.0f };
        const GLfloat l1_diff[4] = { 0.18f, 0.20f, 0.26f, 1.0f };
        const GLfloat zero[4]    = { 0.0f, 0.0f, 0.0f, 1.0f };

        glEnable(GL_LIGHT0);
        glLightfv(GL_LIGHT0, GL_POSITION, l0_pos);
        glLightfv(GL_LIGHT0, GL_DIFFUSE, l0_diff);
        glLightfv(GL_LIGHT0, GL_AMBIENT, l0_amb);
        glLightfv(GL_LIGHT0, GL_SPECULAR, zero);

        glEnable(GL_LIGHT1);
        glLightfv(GL_LIGHT1, GL_POSITION, l1_pos);
        glLightfv(GL_LIGHT1, GL_DIFFUSE, l1_diff);
        glLightfv(GL_LIGHT1, GL_AMBIENT, zero);
        glLightfv(GL_LIGHT1, GL_SPECULAR, zero);
    }
    glLightModeli(GL_LIGHT_MODEL_TWO_SIDE, GL_TRUE);

    glDisable(GL_CULL_FACE);
    glEnable(GL_DEPTH_TEST);
    glDepthFunc(GL_LEQUAL);
    glShadeModel(GL_FLAT);

    if (v->show_grid) {
        scene_begin_ground();
        scene_draw_grid();
        scene_end_ground();
    }

    if (v->show_axes) {
        scene_begin_ground();
        scene_draw_axes();
        scene_end_ground();
    }

    if (v->show_shadow && att != NULL)
        scene_draw_shadow(att);

    scene_draw_cube(att);
}

/* ============================== GLUT 窗口 ============================== */

static void notify_exit(void)
{
    g_stop_req = 1;
    if (g_hook_fired)
        return;
    g_hook_fired = 1;
    if (g_exit_hook != NULL)
        g_exit_hook();
}

static void leave_main_loop(void)
{
#ifdef GLUT_ACTION_ON_WINDOW_CLOSE
    glutLeaveMainLoop();
#else
    exit(0);
#endif
}

static void update_title(void)
{
    char buf[160];

    if (!g_have_att) {
        snprintf(buf, sizeof(buf),
                 "MPU6050 姿态 | 等待数据 ... | 拖动=转视角 滚轮=缩放 q=退出");
    } else {
        snprintf(buf, sizeof(buf),
                 "MPU6050 姿态 | roll %7.2f  pitch %7.2f  yaw %7.2f | "
                 "拖动=转视角 滚轮=缩放 r=复位 q=退出",
                 (double)g_att.roll, (double)g_att.pitch, (double)g_att.yaw);
    }
    glutSetWindowTitle(buf);
}

static void on_display(void)
{
    scene_render(&g_view, &g_att, glutGet(GLUT_WINDOW_WIDTH),
                 glutGet(GLUT_WINDOW_HEIGHT));
    glutSwapBuffers();
}

static void on_timer(int value)
{
    gui_attitude_t snap;

    (void)value;

    if (g_stop_req) {
        notify_exit();
        leave_main_loop();
        return;
    }

    take_snapshot(&snap);
    if (snap.seq != g_last_seq) {
        g_last_seq = snap.seq;
        g_att = snap;
        g_have_att = snap.valid;
    }

    if (++g_title_div >= TITLE_DIV) {
        g_title_div = 0;
        update_title();
    }

    glutPostRedisplay();
    glutTimerFunc(TIMER_MS, on_timer, 0);
}

static void on_reshape(int w, int h)
{
    (void)w;
    (void)h;
    glutPostRedisplay();
}

static void on_mouse(int button, int state, int x, int y)
{
    if (state == GLUT_DOWN) {
        g_mouse_x = x;
        g_mouse_y = y;
    }

    if (button == 3 || button == 4) {
        if (state == GLUT_DOWN) {
            g_view.distance *= (button == 3) ? 0.92f : 1.08f;
            if (g_view.distance < 1.2f)  g_view.distance = 1.2f;
            if (g_view.distance > 20.0f) g_view.distance = 20.0f;
            glutPostRedisplay();
        }
        return;
    }

    g_mouse_down = (state == GLUT_DOWN);
}

static void on_motion(int x, int y)
{
    int dx, dy;

    if (!g_mouse_down)
        return;

    dx = x - g_mouse_x;
    dy = y - g_mouse_y;
    g_mouse_x = x;
    g_mouse_y = y;

    g_view.azimuth   -= (float)dx * 0.4f;
    g_view.elevation += (float)dy * 0.4f;

    if (g_view.elevation >  89.0f) g_view.elevation =  89.0f;
    if (g_view.elevation < -89.0f) g_view.elevation = -89.0f;

    while (g_view.azimuth >= 360.0f) g_view.azimuth -= 360.0f;
    while (g_view.azimuth <    0.0f) g_view.azimuth += 360.0f;

    glutPostRedisplay();
}

static void on_keyboard(unsigned char key, int x, int y)
{
    (void)x;
    (void)y;

    switch (key) {
    case 'q':
    case 'Q':
    case 27:                                        /* ESC */
        notify_exit();
        leave_main_loop();
        break;
    case 'r':
    case 'R':
        g_view.azimuth   = 35.0f;
        g_view.elevation = 25.0f;
        g_view.distance  = 3.6f;
        g_view.fov       = 42.0f;
        glutPostRedisplay();
        break;
    case 'g':
    case 'G':
        g_view.show_grid = !g_view.show_grid;
        glutPostRedisplay();
        break;
    case 'a':
    case 'A':
        g_view.show_axes = !g_view.show_axes;
        glutPostRedisplay();
        break;
    case 's':
    case 'S':
        g_view.show_shadow = !g_view.show_shadow;
        glutPostRedisplay();
        break;
    case '+':
    case '=':
        g_view.distance *= 0.9f;
        if (g_view.distance < 1.2f) g_view.distance = 1.2f;
        glutPostRedisplay();
        break;
    case '-':
    case '_':
        g_view.distance *= 1.1f;
        if (g_view.distance > 20.0f) g_view.distance = 20.0f;
        glutPostRedisplay();
        break;
    default:
        break;
    }
}

#ifdef GLUT_ACTION_ON_WINDOW_CLOSE
static void on_close(void)
{
    notify_exit();
}
#endif

static int pick_glut_args(int argc, char **argv, char **out, int out_max)
{
    static const char *const k_with_value[] = { "-display", "-geometry" };
    static const char *const k_switch[]     = { "-direct", "-indirect", "-iconic" };
    const int n_value  = (int)(sizeof(k_with_value) / sizeof(k_with_value[0]));
    const int n_switch = (int)(sizeof(k_switch) / sizeof(k_switch[0]));
    int n = 0;
    int i, k, keep;

    if (argc > 0 && argv != NULL && n < out_max - 1)
        out[n++] = argv[0];
    else if (n < out_max - 1)
        out[n++] = (char *)"raspi_mpu6050";

    for (i = 1; i < argc && n < out_max - 1; ++i) {
        keep = 0;

        for (k = 0; k < n_value; ++k) {
            if (strcmp(argv[i], k_with_value[k]) == 0) {
                out[n++] = argv[i];
                if (i + 1 < argc && n < out_max - 1)
                    out[n++] = argv[++i];
                keep = 1;
                break;
            }
        }

        if (!keep)
            for (k = 0; k < n_switch; ++k)
                if (strcmp(argv[i], k_switch[k]) == 0) {
                    out[n++] = argv[i];
                    break;
                }
    }

    out[n] = NULL;
    return n;
}

int gui_run(int argc, char **argv, int sample_hz, float distance)
{
    static char  title[32];
    char        *gargv[16];
    int          gargc;

    (void)sample_hz;

    /* 相机 / 模型的初值 */
    g_view.azimuth     = 35.0f;
    g_view.elevation   = 25.0f;
    g_view.distance    = (distance > 0.0f) ? distance : 3.6f;
    if (g_view.distance < 0.5f)  g_view.distance = 0.5f;
    if (g_view.distance > 30.0f) g_view.distance = 30.0f;
    g_view.fov         = 42.0f;
    g_view.show_grid   = 1;
    g_view.show_axes   = 1;
    g_view.show_shadow = 1;

    memset(&g_att, 0, sizeof(g_att));
    g_have_att = 0;
    g_title_div = 0;

    gargc = pick_glut_args(argc, argv, gargv, (int)(sizeof(gargv) / sizeof(gargv[0])));

    glutInit(&gargc, gargv);
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGBA | GLUT_DEPTH);
    glutInitWindowSize(880, 640);

    snprintf(title, sizeof(title), "MPU6050 姿态");
    g_win = glutCreateWindow(title);
    if (g_win == 0) {
        fprintf(stderr, "[gui] 创建窗口失败：检查 DISPLAY 环境变量和 X 服务器\n");
        return -1;
    }

    glEnable(GL_LINE_SMOOTH);
    glEnable(GL_BLEND);
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    glHint(GL_LINE_SMOOTH_HINT, GL_NICEST);

    glutDisplayFunc(on_display);
    glutReshapeFunc(on_reshape);
    glutMouseFunc(on_mouse);
    glutMotionFunc(on_motion);
    glutKeyboardFunc(on_keyboard);


#ifdef GLUT_ACTION_ON_WINDOW_CLOSE
    glutSetOption(GLUT_ACTION_ON_WINDOW_CLOSE, GLUT_ACTION_GLUTMAINLOOP_RETURNS);
    glutCloseFunc(on_close);
#endif

    g_window_open = 1;
    update_title();

    printf("[gui] 窗口已打开，约 %d fps 刷新\n", 1000 / TIMER_MS);
    printf("[gui] 鼠标左键拖动 = 转视角，滚轮 = 缩放\n");
    printf("[gui] 按键：q/ESC 退出，r 复位视角，g 网格，a 坐标轴，s 地面投影，+/- 缩放\n");
    fflush(stdout);

    glutTimerFunc(TIMER_MS, on_timer, 0);
    glutMainLoop();

    glutDestroyWindow(g_win);
    g_window_open = 0;
    notify_exit();
    printf("[gui] 窗口已关闭\n");
    fflush(stdout);
    return 0;
}

/* ============================== 独立线程 ============================== */

static pthread_t g_thread;
static int       g_thread_started;

typedef struct {
    int    argc;
    char **argv;
    int    sample_hz;
    float  distance;
} start_args_t;

static void *gui_thread_main(void *arg)
{
    start_args_t *a = (start_args_t *)arg;

    gui_run(a->argc, a->argv, a->sample_hz, a->distance);

    free(a->argv);
    free(a);
    return NULL;
}

int gui_start(int argc, char **argv, int sample_hz, float distance)
{
    start_args_t *a;
    int i;

    if (g_thread_started)
        return 0;

    a = (start_args_t *)calloc(1, sizeof(*a));
    if (a == NULL)
        return -1;

    a->argc = argc;
    a->sample_hz = sample_hz;
    a->distance = distance;
    a->argv = (char **)calloc((size_t)(argc > 0 ? argc : 0) + 1, sizeof(char *));
    if (a->argv == NULL) {
        free(a);
        return -1;
    }
    for (i = 0; i < argc; ++i)
        a->argv[i] = argv[i];

    if (pthread_create(&g_thread, NULL, gui_thread_main, a) != 0) {
        fprintf(stderr, "[gui] 创建 GUI 线程失败\n");
        free(a->argv);
        free(a);
        return -1;
    }

    g_thread_started = 1;
    return 0;
}

void gui_join(void)
{
    if (!g_thread_started)
        return;

    pthread_join(g_thread, NULL);
    g_thread_started = 0;
}

#else   /* !GUI_HAVE_OPENGL */

/* ===================== 没编译 OpenGL 支持时的空实现 ===================== */

static void no_opengl_hint(void)
{
    fprintf(stderr,
            "[gui] 这个版本没有编译 OpenGL 支持（cmake 时没找到 freeglut/GLU）。\n"
            "[gui] 装好依赖后重新构建：\n"
            "      sudo apt install -y freeglut3-dev libglu1-mesa-dev libgl1-mesa-dev libgl1-mesa-dri\n"
            "      rm -rf build && cmake -S . -B build && cmake --build build -j4\n");
    fflush(stderr);
}

int gui_run(int argc, char **argv, int sample_hz, float distance)
{
    (void)argc;
    (void)argv;
    (void)sample_hz;
    (void)distance;
    no_opengl_hint();
    return -1;
}

int gui_start(int argc, char **argv, int sample_hz, float distance)
{
    (void)argc;
    (void)argv;
    (void)sample_hz;
    (void)distance;
    no_opengl_hint();
    return -1;
}

void gui_join(void)
{
}

#endif  /* GUI_HAVE_OPENGL */
