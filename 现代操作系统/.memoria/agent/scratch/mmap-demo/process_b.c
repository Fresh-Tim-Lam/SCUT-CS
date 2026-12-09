/* process_b.c —— 进程 B：映射同一文件并读取
 * 与课件版的关键差异：课件版 B 没有任何等待，能读到什么完全取决于
 * A 是否恰好已经跑完（靠 shell 的 ./a & 排程，是竞态）。
 * 编译： gcc process_b.c -o b
 */
#include <stdio.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/mman.h>

#define LEN 4096

int main(void)
{
    int fd = open("/tmp/shared.dat", O_RDWR);
    if (fd < 0) { perror("open (请先运行一次 process_a 生成该文件)"); return 1; }

    /* 幂等：保证文件至少 LEN 字节。否则若 B 抢在 A 的 ftruncate 之前 mmap，
     * 访问超出文件末尾的页会直接 SIGBUS。 */
    if (ftruncate(fd, LEN) < 0) { perror("ftruncate"); return 1; }

    char *p = mmap(NULL, LEN, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    if (p == MAP_FAILED) { perror("mmap"); return 1; }

    /* 等 A 把就绪标志写进共享页。同一份物理页，A 的写立刻可见，
     * 不需要任何 read/write 系统调用。这正是教材 3.5.7 说的
     * 「提供一个进程之间的高带宽通道」。
     * 想要正式的同步原语，把这里换成信号量（教材第 10 章习题 29）。 */
    while (p[0] == 0)
        usleep(1000);   /* 忙等会让出 CPU；纯空转的忙等会烧满一个核 */

    printf("B 读取: %s\n", p + 1);

    if (munmap(p, LEN) < 0) { perror("munmap"); return 1; }
    close(fd);
    return 0;
}
