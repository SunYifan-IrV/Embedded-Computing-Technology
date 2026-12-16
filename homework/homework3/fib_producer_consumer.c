/*
 * 多线程实验：生产者 - 消费者（环形队列）实现斐波那契数列
 *
 * 程序结构：
 *   - 线程1（生产者）：每隔 1 秒生成一个斐波那契数，写入容量为 50 的环形队列缓冲区；
 *   - 线程2（消费者）：每次从缓冲区读取 1 个数据并打印到屏幕；
 *   - 线程3（键盘）：等待键盘输入，收到任意输入后通知生产者停止。
 *
 * 结束流程：
 *   用户按任意键（回车） -> 线程3 置停止标志并唤醒所有等待线程
 *      -> 线程1 停止生成并退出
 *      -> 线程2 取出缓冲区中所有剩余数据后退出
 *      -> 主线程 join 三个线程后结束。
 *
 * 同步机制：互斥锁 mutex + 条件变量 not_full / not_empty。
 *
 * 编译（MinGW / Linux 均可）：
 *   gcc fib_producer_consumer.c -o fib_producer_consumer -pthread
 */

#include <stdio.h>
#include <stdlib.h>
#include <pthread.h>
#include <unistd.h>   /* sleep() */

#define BUFFER_SIZE 50   /* 缓冲区容量：50 个单元 */

/* ---------------- 环形队列缓冲区 ---------------- */
typedef struct {
    unsigned long long data[BUFFER_SIZE];  /* 存放数据的数组 */
    int head;    /* 队头下标（读取位置） */
    int tail;    /* 队尾下标（写入位置） */
    int count;   /* 当前缓冲区中元素个数 */
    int stop;    /* 停止标志：1 表示生产者应停止生成 */
} RingBuffer;

/* 全局共享的环形缓冲区 */
RingBuffer buffer = { .head = 0, .tail = 0, .count = 0, .stop = 0 };

/* 同步原语 */
pthread_mutex_t mutex      = PTHREAD_MUTEX_INITIALIZER;  /* 互斥锁 */
pthread_cond_t  not_full   = PTHREAD_COND_INITIALIZER;   /* “缓冲区不满”条件变量 */
pthread_cond_t  not_empty  = PTHREAD_COND_INITIALIZER;   /* “缓冲区不空”条件变量 */

/* ---------------- 线程1：生产者 ---------------- */
void *producer(void *arg)
{
    (void)arg;
    unsigned long long a = 1;   /* 当前斐波那契数 F(1)=1 */
    unsigned long long b = 1;   /* 下一个斐波那契数 F(2)=1 */
    int idx = 1;                /* 序号，仅用于显示 */

    while (1) {
        pthread_mutex_lock(&mutex);

        /* 缓冲区满且尚未收到停止指令时等待 */
        while (buffer.count == BUFFER_SIZE && !buffer.stop) {
            pthread_cond_wait(&not_full, &mutex);
        }

        /* 收到停止指令 -> 退出 */
        if (buffer.stop) {
            pthread_mutex_unlock(&mutex);
            break;
        }

        /* 写入环形队列尾部 */
        buffer.data[buffer.tail] = a;
        buffer.tail = (buffer.tail + 1) % BUFFER_SIZE;
        buffer.count++;

        pthread_cond_signal(&not_empty);   /* 通知消费者：有数据可读 */
        pthread_mutex_unlock(&mutex);

        printf("[生产者] 生成第 %2d 个斐波那契数: %llu\n", idx, a);

        /* 递推计算下一个斐波那契数：a, b -> b, a+b */
        unsigned long long t = a + b;
        a = b;
        b = t;
        idx++;

        sleep(1);   /* 按约 1 秒的间隔生成 */
    }

    printf("[生产者] 线程终止\n");
    return NULL;
}

/* ---------------- 线程2：消费者 ---------------- */
void *consumer(void *arg)
{
    (void)arg;
    int idx = 1;   /* 序号，仅用于显示 */

    while (1) {
        pthread_mutex_lock(&mutex);

        /* 缓冲区空且生产者仍在运行 -> 等待 */
        while (buffer.count == 0 && !buffer.stop) {
            pthread_cond_wait(&not_empty, &mutex);
        }

        /* 缓冲区已空且生产者已停止 -> 所有数据处理完毕，退出 */
        if (buffer.count == 0 && buffer.stop) {
            pthread_mutex_unlock(&mutex);
            break;
        }

        /* 从环形队列头部读取一个数据 */
        unsigned long long val = buffer.data[buffer.head];
        buffer.head = (buffer.head + 1) % BUFFER_SIZE;
        buffer.count--;

        pthread_cond_signal(&not_full);    /* 通知生产者：有空位 */
        pthread_mutex_unlock(&mutex);

        printf("[消费者] 读取第 %2d 个斐波那契数: %llu\n", idx, val);
        idx++;
    }

    printf("[消费者] 线程终止，缓冲区已取空\n");
    return NULL;
}

/* ---------------- 线程3：键盘输入 ---------------- */
void *keyboard(void *arg)
{
    (void)arg;
    printf("提示：按任意键（再按回车）即可结束程序 ...\n");
    getchar();   /* 阻塞等待键盘输入 */

    pthread_mutex_lock(&mutex);
    buffer.stop = 1;               /* 置停止标志 */
    pthread_mutex_unlock(&mutex);

    /* 唤醒可能正在等待的生产者 / 消费者，使其检查停止标志 */
    pthread_cond_broadcast(&not_full);
    pthread_cond_broadcast(&not_empty);

    printf("[键盘] 收到输入，已发出停止指令\n");
    return NULL;
}

/* ---------------- 主线程 ---------------- */
int main(void)
{
    pthread_t t_producer, t_consumer, t_keyboard;

    printf("===== 斐波那契数列 生产者/消费者 多线程程序 =====\n");

    pthread_create(&t_producer, NULL, producer, NULL);
    pthread_create(&t_consumer, NULL, consumer, NULL);
    pthread_create(&t_keyboard, NULL, keyboard, NULL);

    /* 等待三个线程结束 */
    pthread_join(t_producer, NULL);
    pthread_join(t_consumer, NULL);
    pthread_join(t_keyboard, NULL);

    printf("===== 程序结束 =====\n");
    return 0;
}
