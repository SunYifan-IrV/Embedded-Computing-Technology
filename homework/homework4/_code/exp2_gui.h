#ifndef GUI_H
#define GUI_H

#ifdef __cplusplus
extern "C" {
#endif

typedef struct {
    float              roll;
    float              pitch;
    float              yaw;
    float              qw;
    float              qx;
    float              qy;
    float              qz;
    unsigned long long seq;
    int                valid;
} gui_attitude_t;

int gui_supported(void);

int gui_start(int argc, char **argv, int sample_hz, float distance);

int gui_run(int argc, char **argv, int sample_hz, float distance);

void gui_publish(const gui_attitude_t *att);

void gui_set_exit_hook(void (*fn)(void));

void gui_stop(void);

void gui_join(void);

int gui_is_open(void);

#ifdef __cplusplus
}
#endif

#endif /* GUI_H */
