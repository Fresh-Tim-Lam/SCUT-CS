$$
T _ { c e n t e r } = \left[ \begin{array} { c c c c } { { 1 } } & { { 0 } } & { { 0 } } & { { - \frac { { r + l } } { 2 } } } \\ { { 0 } } & { { 1 } } & { { 0 } } & { { - \frac { { t + b } } { 2 } } } \\ { { 0 } } & { { 0 } } & { { 1 } } & { { - \frac { { n + f } } { 2 } } } \\ { { 0 } } & { { 0 } } & { { 0 } } & { { 1 } } \end{array} \right] .
$$

## 逐轴检查

$x = l$ 与 $x = r$ 会被移到关于 0 对称的位置； $y , z$ 方向同理。

此时 长方体中心正确了，但三条边的长度还不一定是 2。

$$
S _ { c a n o n i c a l } = \left[ \begin{array} { c c c c } { { \frac { 2 } { r - l } } } & { { 0 } } & { { 0 } } & { { 0 } } \\ { { 0 } } & { { \frac { 2 } { t - b } } } & { { 0 } } & { { 0 } } \\ { { 0 } } & { { 0 } } & { { \frac { 2 } { n - t } } } & { { 0 } } \\ { { 0 } } & { { 0 } } & { { 0 } } & { { 1 } } \end{array} \right] .
$$

$$
M _ { o r t h o } = S _ { c a n o n i c a l } T _ { c e n t e r } .
$$

对应关系

$$
l \mapsto - 1 , \ r \mapsto 1 ; \ b \mapsto - 1 , \ t \mapsto 1 ; \ f \mapsto - 1 , \ n \mapsto 1 _ { \circ }
$$

$$
\begin{array} { r } { M _ { o r t h o } = \left[ { \begin{array} { c c c c } { \frac { 2 } { r - l } } & { 0 } & { 0 } & { - \frac { r + l } { r - l } } \\ { 0 } & { \frac { 2 } { t - b } } & { 0 } & { - \frac { t + b } { t - b } } \\ { 0 } & { 0 } & { \frac { 2 } { n - f } } & { - \frac { n + f } { n - f } } \\ { 0 } & { 0 } & { 0 } & { 1 } \end{array} } \right] } \end{array}
$$

## 本节沿用 GAMES101 原讲义的记号

相机观察 Z；n,f是近平面、远平面的视空间z坐标，通常均为负数，因此 $n > f _ { \circ }$

![](images/1bdd0efc4e23e617fd8d233c5914149fe84266f161aff589b3cfbb9a52db4015.jpg)

最常见于计算机图形学、艺术和人类视觉；

▶ 距离越远，图像越小；

三维平行线在图像中可能汇聚到消失点。

## 中心投影

所有投影线都通过相机中心。

## 铁路并没有弯曲：汇聚来自透视成像

![](images/c40c2f69bfd1554cd1871a67222b5cf0d0ed14568cd7fcd759ef1fb59596611d.jpg)

## 三维事实

两条铁轨在世界中近似平行。

## 二维图像

它们的投影逐渐靠近，并指向同一个消失点。

## 结论

透视投影一般不保持平行性；它保持的是直线和关联关系。

齐次坐标中，任何非零倍数表示同一个三维点：

$$
( x , y , z , 1 ) ^ { \mathsf { T } } \sim ( k x , k y , k z , k ) ^ { \mathsf { T } } .
$$

例如

$$
( 1 , 0 , 1 , 1 ) ^ { \top } \sim ( 2 , 0 , 2 , 2 ) ^ { \top } .
$$

## 透视的关键

我们可以先构造一个四维结果，让最后的 w等于深度z，再通过齐次除法得到 $x / z$ 与 $y / z _ { \mathrm { { c } } }$

![](images/bf98179ce6151d38492b3a3401638cffd04f207f4c676d52395bf6502153913c.jpg)

1. $M _ { p e r s p  o r t h o }$ ：把视锥压成长方体；

2. $M _ { o r t h o }$ ：把长方体映射到规范立方体。

$$
\boxed { M _ { p e r s p } = M _ { o r t h o } M _ { p e r s p \to o r t h o } } .
$$

## 几何分工

第一步产生近大远小；第二步只做平移和缩放。

## 相似三角形给出x,y的透视缩放

对视空间点 $( x , y , z )$ ，近平面坐标为 $( x ^ { \prime } , y ^ { \prime } , n )$ ：

$$
{ \frac { x ^ { \prime } } { x } } = { \frac { n } { z } } , \qquad { \frac { y ^ { \prime } } { y } } = { \frac { n } { z } } .
$$

因此

$$
X ^ { \prime } = \frac { n } { z } x , \qquad y ^ { \prime } = \frac { n } { z } y .
$$

## 近大远小从哪里来？

n,z都是负的视空间坐标；点越远， $| z |$ 越大，倍率 $| n / z |$ 越小。

我们希望

$$
{ \begin{array} { l } { \left[ { \boldsymbol { X } } \right] } \\ { \left[ { \boldsymbol { y } } \right] } \\ { \left[ { \boldsymbol { Z } } \right] } \end{array} } \longmapsto { \left[ \begin{array} { l } { n x / z } \\ { n y / z } \\ { z } \\ { 1 } \end{array} \right] } \sim \left[ { \begin{array} { l } { n x } \\ { n y } \\ { z ^ { 2 } } \\ { z } \end{array} } \right] .
$$

因而矩阵形式必为

$$
M _ { p e r s p  o r t h o } = [ { \begin{array} { c c c c } { n } & { 0 } & { 0 } & { 0 } \\ { 0 } & { n } & { 0 } & { 0 } \\ { 0 } & { 0 } & { A } & { B } \\ { 0 } & { 0 } & { 1 } & { 0 } \end{array} } ] .
$$

![](images/e47caba32af1717d856d5c4fd99655142f1f1f5aeed03b45fab444da72042b15.jpg)

已知 前两行产生 $\boldsymbol { n } \boldsymbol { x } , \boldsymbol { n } \boldsymbol { y } ;$ 最后一行产生 $w ^ { \prime } = z ;$ 只剩 $A , B _ { \circ }$

近平面满足 $z = n ,$ 。齐次变换后：

要让它与原点齐次等价，应满足

因此

$$
\left[ { \begin{array} { } { c } \\ { y } \\ { n } \\ { 1 } \end{array} } \right] \longmapsto \left[ { \begin{array} { c } { n x } \\ { n y } \\ { A n + B } \\ { n } \end{array} } \right] .
$$

$$
{ \Bigg [ } { \begin{array} { c } { n x } \\ { n y } \\ { A n + B } \\ { n } \end{array} } { \Bigg ] } = n { \Bigg [ } { \begin{array} { c } { x } \\ { y } \\ { n } \\ { 1 } \end{array} } { \Bigg ] } ~ ;
$$

$$
\boxed { A n + B = n ^ { 2 } } .
$$

对远平面中心 $( 0 , 0 , f , 1 ) ^ { \top }$ ：

$$
\left[ \begin{array} { c } { { 0 } } \\ { { 0 } } \\ { { f } } \\ { { 1 } } \end{array} \right] \longmapsto \left[ \begin{array} { c } { { 0 } } \\ { { 0 } } \\ { { A f + B } } \\ { { f } } \end{array} \right] \sim \left[ \begin{array} { c } { { 0 } } \\ { { 0 } } \\ { { f } } \\ { { 1 } } \end{array} \right] .
$$

因而

$$
\boxed { A f + B = f ^ { 2 } } .
$$

注意

这里只约束远平面的深度；远平面上的x,y会按 $n / f$ 缩小，从而与近平面大小匹配。

联立

$$
A n + B = n ^ { 2 } , \qquad A f + B = f ^ { 2 } ,
$$

两式相减得到

$$
A ( n - f ) = ( n - f ) ( n + f ) \quad \Longrightarrow \quad A = n + f .
$$

代回得到

$$
B = n ^ { 2 } - n ( n + f ) = - n f .
$$

结果 深度行是 $( 0 , 0 , n + f , - n f )$ 。

$$
\boxed { M _ { p e r s p  o r t h o } = [ \begin{array} { c c c c } { n } & { 0 } & { 0 } & { 0 } \\ { 0 } & { n } & { 0 } & { 0 } \\ { 0 } & { 0 } & { n + f } & { - n f } \\ { 0 } & { 0 } & { 1 } & { 0 } \end{array} ] }
$$

$$
\boxed { M _ { p e r s p } = M _ { o r t h o } M _ { p e r s p  o r t h o } }
$$

## 完成投影后

矩阵先输出 clip 齐次坐标；随后除以 w才得到 NDC。

## 例题：按顺序缩放、旋转、平移一个三维点

## 已知局部点

$$
\pmb { p } = ( 1 , 0 , 1 , 1 ) ^ { \top } .
$$

## 依次执行：

1. 沿 x 轴放大 2 倍：S(2, 1, 1)；

2. 绕z轴逆时针旋转 $9 0 ^ { \circ } : \ R _ { z } ( 9 0 ^ { \circ } )$ ；

3. 平移 (3, 2, 1)：T(3, 2, 1)。

问题

求最终世界坐标，并写出一个合并矩阵 M。

先判断 对列向量，M 应该写成 TRS 还是 SRT？

$$
S { \pmb p } = { \left[ \begin{array} { l l l l } { 2 } & { 0 } & { 0 } & { 0 } \\ { 0 } & { 1 } & { 0 } & { 0 } \\ { 0 } & { 0 } & { 1 } & { 0 } \\ { 0 } & { 0 } & { 0 } & { 1 } \end{array} \right] } { \left[ \begin{array} { l } { 1 } \\ { 0 } \\ { 1 } \\ { 1 } \end{array} \right] } = { \left[ \begin{array} { l } { 2 } \\ { 0 } \\ { 1 } \\ { 1 } \end{array} \right] } .
$$

$$
R _ { z } ( 9 0 ^ { \circ } ) S { \pmb p } = \left[ \begin{array} { c c c c c c } { 0 } \\ { 2 } \\ { 1 } \\ { 1 } \end{array} \right] , \qquad T R _ { z } S { \pmb p } = \left[ \begin{array} { c c c c c c } { 3 } \\ { 4 } \\ { 0 } \\ { 1 } \end{array} \right] .
$$

![](images/65f80a61ae89a99a1713f4434da5db9242f043cf9f47df8b8ca18a5d892d0ec5.jpg)

检查 旋转把 (2,0) 变成 (0,2)；最后才加平移。

## 例题第 2 步：把三步合并成一个矩阵

$$
M = T R _ { z } S = \left[ \begin{array} { c c c c } { 1 } & { 0 } & { 0 } & { 3 } \\ { 0 } & { 1 } & { 0 } & { 2 } \\ { 0 } & { 0 } & { 1 } & { - 1 } \\ { 0 } & { 0 } & { 0 } & { 1 } \end{array} \right] \left[ \begin{array} { c c c c } { 0 } & { - 1 } & { 0 } & { 0 } \\ { 1 } & { 0 } & { 0 } & { 0 } \\ { 0 } & { 0 } & { 1 } & { 0 } \\ { 0 } & { 0 } & { 0 } & { 1 } \end{array} \right] \left[ \begin{array} { c c c c } { 2 } & { 0 } & { 0 } & { 0 } \\ { 0 } & { 1 } & { 0 } & { 0 } \\ { 0 } & { 0 } & { 1 } & { 0 } \\ { 0 } & { 0 } & { 0 } & { 1 } \end{array} \right]
$$

$$
M = { \left[ \begin{array} { l l l l } { 0 } & { - 1 } & { 0 } & { 3 } \\ { 2 } & { 0 } & { 0 } & { 2 } \\ { 0 } & { 0 } & { 1 } & { - 1 } \\ { 0 } & { 0 } & { 0 } & { 1 } \end{array} \right] } ,
$$

$$
M \pmb { p } = \left[ \begin{array} { c } { 3 } \\ { 4 } \\ { 0 } \\ { 1 } \end{array} \right] .
$$

结论 写成 $T R S _ { \nu }$ ，执行顺序却是 $S  R  T _ { \mathrm { { c } } }$