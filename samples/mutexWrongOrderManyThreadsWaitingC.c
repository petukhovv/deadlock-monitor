#include <stdio.h>
#include <unistd.h>
#include <pthread.h>

pthread_mutex_t lock1, lock2;

void * th1()
{
    pthread_mutex_lock(&lock1);
    sleep(1);
    pthread_mutex_lock(&lock2);
    pthread_mutex_unlock(&lock2);
    pthread_mutex_unlock(&lock1);
    pthread_exit(NULL);
}

void * th2()
{
    pthread_mutex_lock(&lock2);
    sleep(1);
    pthread_mutex_lock(&lock1);
    pthread_mutex_unlock(&lock1);
    pthread_mutex_unlock(&lock2);
    pthread_exit(NULL);
}

int main()
{
    pthread_mutex_init(&lock1,NULL);
    pthread_mutex_init(&lock2,NULL);

    pthread_t t1,t2;

    pthread_create(&t1,NULL,th1,NULL);
    pthread_create(&t2,NULL,th2,NULL);

    pthread_join(t1,NULL);
    pthread_join(t2,NULL);

    return 0;
}