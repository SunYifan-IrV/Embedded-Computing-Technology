/*
 * raspi_mpu6050 实验
 * InvenSense Motion Driver (eMPL 6.1)，使用 MPU6050 片内 DMP
 */
#ifndef _POSIX_C_SOURCE
#define _POSIX_C_SOURCE 200809L
#endif

#include <errno.h>
#include <fcntl.h>
#include <math.h>
#include <pthread.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

#include <linux/i2c-dev.h>
#include <linux/i2c.h>
#include <sys/ioctl.h>

#include "inv_mpu.h"
#include "inv_mpu_dmp_motion_driver.h"

#include "main.h"
#include "auxlibrary.h"
#include "gui.h"

static int g_i2c_fd = -1;
static int g_i2c_errno = 0;

/* Linux 基于 POSIX 的 I2C HAL 实现
 * 由内核驱动提供，用户空间通过 ioctl() 访问
*/

static int i2c_do_rdwr(struct i2c_rdwr_ioctl_data *xfer)
{
    int t;
    for (t = 0; t < I2C_RETRY; t++) {
        int ret = ioctl(g_i2c_fd, I2C_RDWR, xfer);

        if (ret == (int)xfer->nmsgs)
            return 0;
        if (ret >= 0)
            errno = EIO;
        g_i2c_errno = errno;

        if (t + 1 < I2C_RETRY) sleep_ms(I2C_RETRY_DELAY_MS);
    }
    return -1;
}

/* 成功返回 0，失败返回非 0 */
int linux_i2c_write(unsigned char slave_addr, unsigned char reg_addr,
                    unsigned char length, unsigned char const *data)
{
    unsigned char buf[1 + 32];

    if (g_i2c_fd < 0 || length > 32)
        return -1;

    buf[0] = reg_addr;
    /* Blank 1: 将数据复制到缓冲区 */
    if (length)
        memcpy(buf + 1, data, length);

    struct i2c_msg msg = {
        .addr = slave_addr,    // 7 位地址
        .flags = 0,
        .len = (unsigned short)(length + 1),
        .buf = buf
    };
    struct i2c_rdwr_ioctl_data xfer = {
        .msgs = &msg,
        .nmsgs = 1
    };

    return i2c_do_rdwr(&xfer);
}

/* Burst 传输：写寄存器地址 → 重复起始 → 读数据，原子操作 */
int linux_i2c_read(unsigned char slave_addr, unsigned char reg_addr,
                   unsigned char length, unsigned char *data)
{
    unsigned char reg = reg_addr;

    if (g_i2c_fd < 0)
        return -1;

    struct i2c_msg msgs[2] = {
        {
            .addr = slave_addr,
            .flags = 0,
            .len = 1,
            .buf = &reg
        },
        {
            .addr = slave_addr,
            .flags = I2C_M_RD,
            .len = (unsigned short)length,
            .buf = data
        }
    };

    struct i2c_rdwr_ioctl_data xfer = {
        .msgs = msgs,
        .nmsgs = 2
    };

    return i2c_do_rdwr(&xfer);
}

void linux_delay_ms(unsigned long num_ms)
{
    sleep_ms(num_ms);
}

/* 单调绝对时钟 CLOCK_MONOTONIC，DMP 的 FIFO 时间戳依赖它 */
void linux_get_ms(unsigned long *count)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    *count = (unsigned long)((uint64_t)ts.tv_sec * 1000ULL +
                             (uint64_t)ts.tv_nsec / 1000000ULL);
}

/* 初始化 DMP */
static int mpu_dmp_init(int sample_hz)
{
    int ret;
    unsigned char who = 0;
    struct int_param_s int_param;

    ret = linux_i2c_read(0x68, 0x75, 1, &who) != 0;
    if (ret != 0) {
        fprintf(stderr, "[init] I2C device error: No response when reading WHO_AM_I(0x75)"
                        " (errno=%d: %s)\n", g_i2c_errno, strerror(g_i2c_errno));
        return ERROR_I2C_NO_RESP;
    }
    if (who != 0x68) {
        return ERROR_BAD_WHO_AM_I;
    }

    memset(&int_param, 0, sizeof(int_param));

    /* 唤醒芯片、校验 WHO_AM_I、建立寄存器表 */
    ret = mpu_init(&int_param);
    if (ret != 0)
        return ERROR_MPU_INIT;

    /* 打开陀螺与加速度计 */
    ret = mpu_set_sensors(INV_XYZ_GYRO | INV_XYZ_ACCEL);
    if (ret != 0)
        return ERROR_SET_SENSOR;

    /* 让传感器数据进 FIFO */
    ret = mpu_configure_fifo(INV_XYZ_GYRO | INV_XYZ_ACCEL);
    if (ret != 0)
        return ERROR_CONFIG_FIFO;

    /* 采样率 */
    ret = mpu_set_sample_rate((unsigned short)sample_hz);
    if (ret != 0)
        return ERROR_SET_RATE;

    ret = dmp_load_motion_driver_firmware();
    if (ret != 0)
        return ERROR_LOAD_MOTION_DRIVER;

    /* 告诉 DMP 芯片的安装方向 */
    ret = dmp_set_orientation(inv_orientation_matrix_to_scalar(gyro_orientation));
    if (ret != 0)
        return ERROR_SET_ORIENTATION;

    /* 设置需要的 DMP 特性 */
    ret = dmp_enable_feature(DMP_FEATURE_6X_LP_QUAT | DMP_FEATURE_TAP |
                             DMP_FEATURE_ANDROID_ORIENT |
                             DMP_FEATURE_SEND_RAW_ACCEL |
                             DMP_FEATURE_SEND_CAL_GYRO |
                             DMP_FEATURE_GYRO_CAL);
    if (ret != 0)
        return ERROR_ENABLE_FEATURE;

    /* DMP 输出率（上限 200Hz） */
    ret = dmp_set_fifo_rate((unsigned short)sample_hz);
    if (ret != 0)
        return ERROR_SET_FIFO_RATE;

    ret = setup_bias();
    if (ret < 0)
        return ERROR_SELF_TEST;

    mpu_reset_fifo();

    /* 启动 DMP */
    ret = mpu_set_dmp_state(1);
    if (ret != 0)
        return ERROR_DMP_STATE;

    return 0;
}

/* 取一帧姿态 */
static int mpu_dmp_get_data(float *pitch, float *roll, float *yaw)
{
    short gyro[3], accel[3], sensors;
    unsigned long timestamp;
    unsigned char more;
    long quat[4];
    float q0 = 1.0f, q1 = 0.0f, q2 = 0.0f, q3 = 0.0f;
    int got = 0;

    /* 一次抽干 FIFO，只保留最新一帧，避免溢出丢包。 */
    do {
        if (dmp_read_fifo(gyro, accel, quat, &timestamp, &sensors, &more))
            break;                      /* FIFO 空，或校验失败已复位 */
        if (sensors & INV_WXYZ_QUAT) {
            /* quat 是 Q30 定点数，已在驱动里按 32 位有符号组装 */
            q0 = (float)quat[0] / Q30;
            q1 = (float)quat[1] / Q30;
            q2 = (float)quat[2] / Q30;
            q3 = (float)quat[3] / Q30;
            got = 1;
        }
    } while (more);

    if (!got)
        return -1;

    /* 四元数 → 欧拉角 */
    *pitch = asinf(-2.0f * q1 * q3 + 2.0f * q0 * q2) * RAD2DEG;
    *roll  = atan2f(2.0f * q2 * q3 + 2.0f * q0 * q1,
                    -2.0f * q1 * q1 - 2.0f * q2 * q2 + 1.0f) * RAD2DEG;
    *yaw   = atan2f(2.0f * (q0 * q3 + q1 * q2),
                    q0 * q0 + q1 * q1 - q2 * q2 - q3 * q3) * RAD2DEG;
    return 0;
}

static const char *err_str(int rc)
{
    switch (rc) {
    case ERROR_MPU_INIT:           return "mpu_init 失败";
    case ERROR_I2C_NO_RESP:        return "I2C 无响应";
    case ERROR_BAD_WHO_AM_I:       return "WHO_AM_I != 0x68";  // 芯片不是 MPU6050（兼容片跑不了 DMP）
    case ERROR_SET_SENSOR:         return "mpu_set_sensors 失败";
    case ERROR_CONFIG_FIFO:        return "mpu_configure_fifo 失败";
    case ERROR_SET_RATE:           return "mpu_set_sample_rate 失败";
    case ERROR_LOAD_MOTION_DRIVER: return "dmp_load_motion_driver_firmware 失败";
    case ERROR_SET_ORIENTATION:    return "dmp_set_orientation 失败";
    case ERROR_ENABLE_FEATURE:     return "dmp_enable_feature 失败";
    case ERROR_SET_FIFO_RATE:      return "dmp_set_fifo_rate 失败";
    case ERROR_SELF_TEST:          return "零偏标定失败";
    case ERROR_DMP_STATE:          return "mpu_set_dmp_state 失败";
    default:                       return "未知错误";
    }
}


typedef struct {
    float roll, pitch, yaw;         /* 单位：degree */
    unsigned long seq;              /* 刷新序号，可用来判断是否卡住 */
    struct timespec stamp;          /* 刷新时刻 */
    int valid;
} attitude_t;

static attitude_t      g_att;
static pthread_mutex_t g_att_lock = PTHREAD_MUTEX_INITIALIZER;
// 采样线程同步标记
static volatile sig_atomic_t g_run = 1;

static void on_signal(int sig)
{
    // 主进程接收 SIGINT/SIGTERM 信号
    (void)sig;
    g_run = 0;
    gui_stop();   
}

/* 窗口里按 q/ESC 或点关闭按钮时，由 GUI 线程回调这里：
 * 把运行标志清零，采样线程/打印线程自然收尾。 */
static void on_gui_exit(void)
{
    g_run = 0;
}

static unsigned long long now_us(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (unsigned long long)ts.tv_sec * 1000000ULL +
           (unsigned long long)ts.tv_nsec / 1000ULL;
}

static void sleep_until_us(unsigned long long deadline_us)
{
    struct timespec ts;
    ts.tv_sec = (time_t)(deadline_us / 1000000ULL);
    ts.tv_nsec = (long)((deadline_us % 1000000ULL) * 1000ULL);
    if (clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &ts, NULL) == -1 &&
        errno == EINTR)
        return;
}

// 任务线程，是一个指针函数
static void *printer_thread(void *hz)
{
    const unsigned long long period_us =
        (unsigned long long)(1000000.0 / *(const double *)hz + 0.5);
    unsigned long long next = now_us();

    while (g_run) {
        attitude_t data;

        /* Blank 2: 获取姿态数据，处理竞态条件 */
        pthread_mutex_lock(&g_att_lock);
        data = g_att;
        pthread_mutex_unlock(&g_att_lock);

        if (data.valid) {
            printf("[%6lu]  roll=%8.2f  pitch=%8.2f  yaw=%8.2f\n",
                   data.seq, data.roll, data.pitch, data.yaw);
            fflush(stdout);
        }

        next += period_us;
        sleep_until_us(next);
    }
    return NULL;
}

// 主线程
static void run_sampler(int sample_hz)
{
    const unsigned long long period_us = 1000000ULL / (unsigned long long)sample_hz;
    unsigned long long next = now_us();

    printf("[main] Sampler Thread: %d Hz\n", sample_hz);

    while (g_run) {
        float roll, pitch, yaw;

        if (mpu_dmp_get_data(&pitch, &roll, &yaw) == 0) {

            pthread_mutex_lock(&g_att_lock);
            g_att.roll = roll;
            g_att.pitch = pitch;
            g_att.yaw = yaw;
            clock_gettime(CLOCK_MONOTONIC, &g_att.stamp);
            g_att.seq++;
            g_att.valid = 1;
            pthread_mutex_unlock(&g_att_lock);
            {
                gui_attitude_t pub = { .roll = roll, .pitch = pitch, .yaw = yaw,
                                       .valid = 1 };
                gui_publish(&pub);
            }
        }

        next += period_us;
        sleep_until_us(next);

        if (now_us() > next + 5 * period_us)
            next = now_us() + period_us;
    }
}

static void usage(const char *program_name)
{
    printf(
        "Usage: %s [Options]\n"
        "  -d <dev>   I2C fd    Default %s\n"
        "  -r <hz>    Attitude Sample Rate\n"
        "  -p <hz>    Printer Rate\n"
        "  -g         OpenGL Window (-g only, no terminal print needed)\n"
        "  -z <d>     OpenGL Camera Distance, 0.5 ~ 30, Default 3.6\n"
        "  -h         Help\n",
        program_name, DEFAULT_I2C_DEV);
}

int main(int argc, char **argv)
{
    const char *i2c_dev = DEFAULT_I2C_DEV;
    int sample_hz = DEFAULT_SAMPLE_HZ;
    double print_hz = DEFAULT_PRINT_HZ;
    int use_gui = 0;
    float cam_distance = 0.0f;      /* <= 0 时用 gui.c 里的默认值 3.6 */
    pthread_t printer;
    int opt, rc;

    while ((opt = getopt(argc, argv, "d:r:p:gz:h")) != -1) {
        switch (opt) {
        case 'd': i2c_dev = optarg; break;
        case 'r': sample_hz = atoi(optarg); break;
        case 'p': print_hz = atof(optarg); break;
        case 'g': use_gui = 1; break;
        case 'z': cam_distance = (float)atof(optarg); break;
        case 'h': usage(argv[0]); return 0;
        default:  usage(argv[0]); return 1;
        }
    }

    if (sample_hz < 4 || sample_hz > 200) {
        fprintf(stderr, "Error: -r must be between 4 and 200\n");
        return 1;
    }
    if (print_hz <= 1 || print_hz > 100) {
        fprintf(stderr, "Error: -p must be between 1 and 100\n");
        return 1;
    }
    if (cam_distance != 0.0f && (cam_distance < 0.5f || cam_distance > 30.0f)) {
        fprintf(stderr, "Error: -z must be between 0.5 and 30\n");
        return 1;
    }

    g_i2c_fd = open(i2c_dev, O_RDWR | O_CLOEXEC);
    if (g_i2c_fd < 0) {
        fprintf(stderr, "Error: Failed to open %s: %s\n", i2c_dev, strerror(errno));
        return 1;
    }

    signal(SIGINT, on_signal);
    signal(SIGTERM, on_signal);

    rc = mpu_dmp_init(sample_hz);
    if (rc != 0) {
        fprintf(stderr, "[main] Init failed: %s\n", err_str(rc));
        close(g_i2c_fd);
        return 1;
    }
    printf("[main] MPU6050 DMP Init.\n");

    // printer_thread 作为函数指针传参
    if (pthread_create(&printer, NULL, printer_thread, &print_hz) != 0) {
        fprintf(stderr, "Error: Failed to create printer thread: %s\n", strerror(errno));
        close(g_i2c_fd);
        return 1;
    }

    /* OpenGL 窗口（-g）：gui_start() 自己起一个线程跑 GLUT 主循环并立刻返回，
     * 所以采样线程照常启动，两边只通过姿态快照打交道。
     * 窗口里按 q/ESC 会回调 on_gui_exit() 把 g_run 清零。 */
    if (use_gui) {
        gui_set_exit_hook(on_gui_exit);
        if (gui_start(argc, argv, sample_hz, cam_distance) != 0)
            fprintf(stderr, "[main] OpenGL 窗口没起来，继续用终端打印\n");
    }


    /* Blank 3: 启动所有线程 */
    run_sampler(sample_hz);

    pthread_join(printer, NULL);

    gui_stop();
    gui_join();
    printf("\n[main] Exit.\n");

    close(g_i2c_fd);
    return 0;
}
