## 正交投影第一步：把视体中心移到原点

$$
T _ {c e n t e r} = \left[ \begin{array}{c c c c} 1 & 0 & 0 & - \frac {r + l}{2} \\ 0 & 1 & 0 & - \frac {t + b}{2} \\ 0 & 0 & 1 & - \frac {n + f}{2} \\ 0 & 0 & 0 & 1 \end{array} \right].
$$

## 逐轴检查

$x = l$ 与 $x = r$ 会被移到关于 0 对称的位置； $y , z$ 方向同理。

此时 长方体中心正确了，但三条边的长度还不一定是 2。

## 正交投影第二步：把三条边缩放为 2

$$
S _ {\text {canonical}} = \left[ \begin{array}{c c c c} \frac {2}{r - l} & 0 & 0 & 0 \\ 0 & \frac {2}{t - b} & 0 & 0 \\ 0 & 0 & \frac {2}{n - f} & 0 \\ 0 & 0 & 0 & 1 \end{array} \right].
$$

$$
M _ {\text {ortho}} = S _ {\text {canonical}} T _ {\text {center}}.
$$

对应关系

$$
l \mapsto - 1, r \mapsto 1; b \mapsto - 1, t \mapsto 1; f \mapsto - 1, n \mapsto 1 _ {\circ}
$$

## 正交投影矩阵：平移与缩放的乘积

$$
\boxed {M _ {o r t h o} = \left[ \begin{array}{c c c c} \frac {2}{r - l} & 0 & 0 & - \frac {r + l}{r - l} \\ 0 & \frac {2}{t - b} & 0 & - \frac {t + b}{t - b} \\ 0 & 0 & \frac {2}{n - f} & - \frac {n + f}{n - f} \\ 0 & 0 & 0 & 1 \end{array} \right]}
$$

## 本节沿用 GAMES101 原讲义的记号

相机观察 Z；n f是近平面、远平面的视空间z坐标，通常均为负数，因此 $n > f _ { \circ }$

## 透视投影：远处更小，平行线可能汇聚

![](images/c2654e03408812eedcda442258bbf0324c5101e2e6dae125f7ff8f034793af2b.jpg)

<details>
<summary>text_image</summary>

image plane
eye
</details>

▶ 最常见于计算机图形学、艺术和人类视觉；  
▶ 距离越远，图像越小；  
三维平行线在图像中可能汇聚到消失点。

## 中心投影

所有投影线都通过相机中心。

## 铁路并没有弯曲：汇聚来自透视成像

![](images/07f8c1595164d74cbd29a37876eb27ca55d58f68ab1ba721b42a12212006e9ec.jpg)

<details>
<summary>natural_image</summary>

Rear view of a railway track with wooden tracks and gravel, surrounded by trees and distant mountains (no visible text or symbols)
</details>

## 三维事实

两条铁轨在世界中近似平行。

## 二维图像

它们的投影逐渐靠近，并指向同一个消失点。

## 结论

透视投影一般不保持平行性；它保持的是直线和关联关系。

## 透视推导先利用齐次坐标的等价性

齐次坐标中，任何非零倍数表示同一个三维点：

$$
(x, y, z, 1) ^ {\top} \sim (k x, k y, k z, k) ^ {\top}.
$$

例如

$$
(1, 0, 1, 1) ^ {\mathsf {T}} \sim (2, 0, 2, 2) ^ {\mathsf {T}}.
$$

## 透视的关键

我们可以先构造一个四维结果，让最后的 w等于深度z，再通过齐次除法得到 $x / z$ 与 $y / z _ { \mathrm { { c } } }$

## 两阶段思路：先压缩视锥，再做正交投影

![](images/d0dc04c0e52fbc43f36262c1f445260a32944b51cac24b9af6fb9d015af51c0c.jpg)

1. $M _ { p e r s p  o r t h o }$ ：把视锥压成长方体；  
2. $M _ { o r t h o }$ ：把长方体映射到规范立方体。

$$
M _ {p e r s p} = M _ {o r t h o} M _ {p e r s p \rightarrow o r t h o} \mid .
$$

## 几何分工

第一步产生近大远小；第二步只做平移和缩放。

## 相似三角形给出x,y的透视缩放

对视空间点 $( x , y , z )$ ，近平面坐标为 $( x ^ { \prime } , y ^ { \prime } , n )$ ：

$$
\frac {x ^ {\prime}}{x} = \frac {n}{z}, \quad \frac {y ^ {\prime}}{y} = \frac {n}{z}.
$$

因此

$$
x ^ {\prime} = \frac {n}{z} x, \qquad y ^ {\prime} = \frac {n}{z} y.
$$

## 近大远小从哪里来？

n,z都是负的视空间坐标；点越远， $| z |$ 越大，倍率 $| n / z |$ 越小。