@echo off
REM ============================================================
REM  雨课堂 PPT 抓取专用 Edge 启动器
REM  双击运行这个文件，Edge 就会打开雨课堂登录页
REM  登录后这个窗口会一直活着，不会被杀
REM  启动后这个黑色命令行窗口可以关掉
REM ============================================================

start "" "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" ^
  --user-data-dir=C:\Temp\EdgeYktGrab ^
  --profile-directory=YktGrab ^
  --no-default-browser-check ^
  --remote-debugging-port=9222 ^
  --remote-debugging-address=127.0.0.1 ^
  "https://changjiang.yuketang.cn/v2/web/studentLog/25011003?university_id=2627&platform_id=3&classroom_id=25011003"

REM 立刻退出这个命令行窗口，不阻塞 Edge
exit
