#define DEFAULT_I2C_DEV     "/dev/i2c-1"
#define DEFAULT_SAMPLE_HZ   100
#define DEFAULT_PRINT_HZ    10

/* 错误码 */
#define ERROR_MPU_INIT              -1
#define ERROR_SET_SENSOR            -2
#define ERROR_CONFIG_FIFO           -3
#define ERROR_SET_RATE              -4
#define ERROR_LOAD_MOTION_DRIVER    -5
#define ERROR_SET_ORIENTATION       -6
#define ERROR_ENABLE_FEATURE        -7
#define ERROR_SET_FIFO_RATE         -8
#define ERROR_SELF_TEST             -9
#define ERROR_DMP_STATE            -10
#define ERROR_I2C_NO_RESP          -11
#define ERROR_BAD_WHO_AM_I         -12

#define I2C_RETRY           2
#define I2C_RETRY_DELAY_MS  1

#define Q30  1073741824.0f           /* 2^30，DMP 四元数的定标 */
#define RAD2DEG  57.2957795f         /* 180/pi */

int linux_i2c_write(unsigned char slave_addr, unsigned char reg_addr,
                    unsigned char length, unsigned char const *data);
int linux_i2c_read(unsigned char slave_addr, unsigned char reg_addr,
                   unsigned char length, unsigned char *data);
void linux_delay_ms(unsigned long num_ms);
void linux_get_ms(unsigned long *count);