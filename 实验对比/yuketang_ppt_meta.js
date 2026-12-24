// 长江雨课堂 计算机网络 PPT 抓取 — 完整元数据
// 课程: 计算机网络 (24计科1班, 袁华老师, 2026秋)
// classroom_id: 25011003, sku_id: 12336640, course_id: 1743477
//
// ⚠️ 抓取限制 (2026-12-16 确认):
//   1. 老师没有开启任何一堂课的回放 (showPlayback=0)
//   2. 老师没有上传 .pptx 到资源库/课件库
//   3. 学生角色 courseware API 全部返回占位符 {"2627": 50410832}
//   4. presentation/slides/pages API 全部 403 或空响应
//   => 目前无技术途径下载这些 PPT

const CLASSROOM_ID = 25011003;
const SKU_ID = 12336640;
const COURSE_ID = 1743477;

// 回放 URL 格式: /v2/web/student-lesson-report/{classroom_id}/{courseware_id}/{activity_id}
const LESSONS = [
  // id, courseware_id, title, date (create_time ms)
  { id: 36332391, cw_id: '1833036268998364800', title: '实验相关：路由器的基本操作', date: '2026-12-04' },
  { id: 36183950, cw_id: '1830080632148816384', title: '实验2：报文抓取和协议分析', date: '2026-11-30' },
  { id: 36116242, cw_id: '1827235921620730624', title: '第七章 应用层_2', date: '2026-11-26' },
  { id: 36045224, cw_id: '1825787230183785728', title: '第六章 传输层_3', date: '2026-11-24' },
  { id: 35921242, cw_id: '1822160928780413952', title: '第六章 传输层_2', date: '2026-11-19' },
  { id: 35847572, cw_id: '1820713883917750912', title: '第六章 传输层_1', date: '2026-11-17' },
  { id: 35643851, cw_id: '1815639939854528384', title: '第五章 网络层（Part3）其他', date: '2026-11-10' },
  { id: 35503163, cw_id: '1812011540200359296', title: '第五章 网络层（Part2）路由选择_2', date: '2026-11-05' },
  { id: 35425916, cw_id: '1810562066760547968', title: '第五章 网络层（Part2）路由选择_1', date: '2026-11-03' },
  { id: 35200030, cw_id: '1805490076126980608', title: '第五章_Part1_IPv4协议_续&IPv6', date: '2026-10-27' },
  { id: 35052298, cw_id: '1801865687519086976', title: '第五章_Part1_IPv4协议_续', date: '2026-10-22' },
  { id: 34968051, cw_id: '1800415299402377344', title: '第四章MAC2剩&第五章Part1', date: '2026-10-20' },
  { id: 34576527, cw_id: '1792446415814269312', title: '第四章 介质访问控制子层_1&2', date: '2026-10-09' },
  { id: 34401446, cw_id: '1785197964001288448', title: '第四章 介质访问控制子层（1）', date: '2026-09-30' },
  { id: 34233254, cw_id: '1780122271517092096', title: '第3章_数据链路层(2)', date: '2026-09-24' },
  { id: 34125188, cw_id: '1778670764662011776', title: '第3章 数据链路层(1)', date: '2026-09-22' },
  { id: 34091277, cw_id: '1777228567307629184', title: '第2章 物理层（2）_续', date: '2026-09-20' },
  { id: 33988854, cw_id: '1775045717606924288', title: '第2章 物理层（2）', date: '2026-09-17' },
  { id: 33876570, cw_id: '1771415993358078592', title: '第1章 绪论（2）', date: '2026-09-12' },
  { id: 33737689, cw_id: '1766350695030377472', title: '第1章（1） 绪论&（2）', date: '2026-09-05' },
];

// 关键 API:
// - 课堂列表: GET /v2/api/web/logs/learn/{classroom_id}?actype=14&page=0&offset=50&sort=-1
// - 课件详情(学生受限): GET /v2/api/web/courseware/{courseware_id}?classroom_id={cd}&role=5
// - Lesson 基本信息: GET /api/v3/classroom-report/lesson/basic-info?lesson_id={courseware_id}
// - 回放页(只有开了回放才有 PPT): /v2/web/student-lesson-report/{cd}/{courseware_id}/{activity_id}
// - Presenter 课件库(老师上传的 pptx): /v/cards/ppt_file/list (学生通常为空)

export { CLASSROOM_ID, SKU_ID, COURSE_ID, LESSONS };
