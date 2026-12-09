/* process_a.c —— 进程 A：建立映射并写入
 * 相对课件版本的修正见 README.md
 * 编译： gcc process_a.c -o a
 */
#include <stdio.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/mman.h>

#define LEN 4096

int main(void)
{
    int fd = open("/tmp/shared.dat", O_RDWR | O_CREAT, 0666);
    if (fd < 0) { perror("open"); return 1; }

    /* 修正①：接文件描述符的是 ftruncate()；truncate() 的第一个参数是「路径名」。
     * 课件版写成 truncate(fd, 4096)，fd 会被当成 char* 解引用。
     * 不做这一步就 mmap 一段超出文件长度的区域，写第一笔就会收到 SIGBUS。 */
    if (ftruncate(fd, LEN) < 0) { perror("ftruncate"); return 1; }

    char *p = mmap(NULL, LEN, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    if (p == MAP_FAILED) { perror("mmap"); return 1; }

    /* 修正②：先清零整页，保证「p[0] == 0」在 A 写入之前一定成立。
     * 否则页里若残留上一轮的旧内容，B 的就绪判断会提前通过。 */
    memset(p, 0, LEN);

    /* 修正③：先写内容到 p+1，最后才写 p[0] 作为「就绪标志」。
     * 若直接 strcpy(p, "...") 再由 B 轮询 p[0]，B 可能在 A 写到一半时
     * 看到 p[0] 已非 0，读出一截残缺字符串。单字节写在页内是原子的。 */
    strcpy(p + 1, "Hello from Process A!");
    p[0] = 'A';

    printf("A 写入: %s\n", p + 1);
    fflush(stdout);

    /* 解除映射：删掉的是本进程的页表项，不是文件。
     * MAP_SHARED 的脏页此后由内核回写线程落盘；只要 B 还映射着同一页，
     * 它看到的就是同一份页缓存，内容立刻可见。 */
    if (munmap(p, LEN) < 0) { perror("munmap"); return 1; }
    close(fd);
    return 0;
}
