static void sleep_ms(unsigned long ms)
{
    struct timespec ts;
    ts.tv_sec = (time_t)(ms / 1000UL);
    ts.tv_nsec = (long)(ms % 1000UL) * 1000000L;
    // 被信号打断则继续睡完剩余时间
    while (nanosleep(&ts, &ts) == -1 && errno == EINTR) ;
}

/* 芯片在板子上的安装方向，DMP 自己完成轴映射 */
static signed char gyro_orientation[9] = {
    -1,  0,  0,
     0, -1,  0,
     0,  0,  1
};

/* 来自 InvenSense MPL 示例，把方向矩阵转成 DMP 用的标量编码 */
static unsigned short inv_row_2_scale(const signed char *row)
{
    unsigned short b;

    if (row[0] > 0)
        b = 0;
    else if (row[0] < 0)
        b = 4;
    else if (row[1] > 0)
        b = 1;
    else if (row[1] < 0)
        b = 5;
    else if (row[2] > 0)
        b = 2;
    else if (row[2] < 0)
        b = 6;
    else
        b = 7;      /* error */
    return b;
}

static unsigned short inv_orientation_matrix_to_scalar(const signed char *mtx)
{
    unsigned short scalar;
    scalar  = inv_row_2_scale(mtx);
    scalar |= inv_row_2_scale(mtx + 3) << 3;
    scalar |= inv_row_2_scale(mtx + 6) << 6;
    return scalar;
}

static int calibrate_gyro_bias(void)
{
    enum { N = 200 };
    long  sum[3] = {0, 0, 0};
    short gmin[3] = {32767, 32767, 32767};
    short gmax[3] = {-32768, -32768, -32768};
    long  bias[3];
    float sens = 16.4f;                 /* ±2000dps，仅用于打印 */
    short g[3];
    unsigned long ts;
    int i, k, n = 0, moving = 0;

    for (i = 0; i < N; i++) {
        if (mpu_get_gyro_reg(g, &ts) != 0) {
            sleep_ms(5);
            continue;
        }
        for (k = 0; k < 3; k++) {
            sum[k] += g[k];
            if (g[k] < gmin[k]) gmin[k] = g[k];
            if (g[k] > gmax[k]) gmax[k] = g[k];
        }
        n++;
        sleep_ms(5);
    }

    if (n < N / 4)
        return -1;

    for (k = 0; k < 3; k++)
        bias[k] = (long)(((long long)sum[k] * 65536LL) / n);

    if (dmp_set_gyro_bias(bias) != 0)
        return -1;

    mpu_get_gyro_sens(&sens);
    if (sens <= 0.0f) sens = 16.4f;
    printf("[init] Software Static Zero-Calibration: GyroBias = %.3f / %.3f / %.3f deg/s\n",
           (double)(sum[0] / n) / sens, (double)(sum[1] / n) / sens, (double)(sum[2] / n) / sens);

    /* 峰峰值过大说明标定时传感器在动（40 LSB ≈ 2.4 deg/s） */
    for (k = 0; k < 3; k++)
        if ((long)(gmax[k] - gmin[k]) > 40)
            moving = 1;

    return moving ? -2 : 0;
}

/* 写入 DMP 的零偏。优先用厂商自检（能顺带标定加速度零偏），自检不通过就退化为
 * 软件静态标定（只能标陀螺零偏）。
 * 返回 0 = 自检通过；1 = 自检未通过但软件标定成功；-1 = 失败 */
static int setup_bias(void)
{
    long gyro[3], accel[3];
    float sens = 16.4f;
    unsigned short accel_sens = 16384;
    int result, rc;

    result = mpu_run_self_test(gyro, accel);
    if (result == 0x3) {
        mpu_get_gyro_sens(&sens);
        if (sens <= 0.0f)
            sens = 16.4f;
        gyro[0] = (long)(gyro[0] * sens);
        gyro[1] = (long)(gyro[1] * sens);
        gyro[2] = (long)(gyro[2] * sens);
        if (dmp_set_gyro_bias(gyro) != 0)
            return -1;

        mpu_get_accel_sens(&accel_sens);
        accel[0] *= accel_sens;
        accel[1] *= accel_sens;
        accel[2] *= accel_sens;
        if (dmp_set_accel_bias(accel) != 0)
            return -1;

        printf("[init] Hardware Self-Test Passed\n");
        return 0;
    }

    /* result 的 bit0=陀螺通过、bit1=加速度通过 */

    rc = calibrate_gyro_bias();
    if (rc == -1) {
        printf("[init] Error: Software zero-bias calibration failed (I2C read failed)\n");
        return -1;
    }
    if (rc == -2)
        printf("[init] Warning: Motion detected during calibration, zero-bias may be inaccurate.\n");
    printf("[init] Note: Self-test failed, accelerometer zero-bias cannot be measured.\n");
    return 1;
}