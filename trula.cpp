#include <pthread.h>
#include <stdio.h>

void* thread_func(void* arg){
     int x= *(int*)arg;
     printf("thread receive %d\n",x);
     return 0;
}


int main(void){
    pthread_t tid;
    int x = 666;
    pthread_create(&tid, NULL, thread_func, &x);

    pthread_join(tid,NULL);

    return 0;
    
}