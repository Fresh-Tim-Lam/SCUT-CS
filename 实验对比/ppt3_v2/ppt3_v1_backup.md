# 目录

信号的时域分析

√ 连续时间基本信号

系统的时域分析

√ 线性非时变系统的时域描述
√ 连续LTI系统响应的时域分析
√冲激响应表示的连续系统特性

---

## 系统的时域分析

## 理工AI助教信号与系统

系统时域分析的主要内容是什么？

![](.memoria/images/c1898bc6c122533d4e94774047bbde079b718dd2eba50e8276495ca6146e6771.jpg)

12/25 10:39

![](.memoria/images/7d92a7dcd860de67ab87043fd5483c58abca9b23ade7fed9e186613bf646ef83.jpg)

## 一、系统描述

对于连续时间线性时不变系统，可通过常系数线性微分方程描述；离散时间线性时不变系统则通过差分方程描述。

还可通过系统的冲激响应（连续系统）或单位脉冲响应（离散系统）来描述系统的时域特性。

## 二、揭示相互作用机理

揭示信号与系统在时域相互作用的机理，如连续系统输出的零状态响应等于输入信号和系统冲激响应的卷积；离散系统输出的零状态响应等于输入信号和系统单位脉冲响应的卷积和。

---

# 线性非时变系统的时域描述

![](.memoria/images/4917f2d0731420c76454d7b4689f9d83fa2cd33e6b3098819bc54bde318c7255.jpg)

时域描述：建立系统输出与输入之间的约束关系

---

## 1. 连续LTI系统的时域描述

![](.memoria/images/bca6a65777a668aec2d2ca6d5ea736066eb29fcf47cd2490fb5411144d7bb1ca.jpg)

输入：x(t);

输出：i(t)

根据KVL，可得

$$
L \frac { \mathrm { d } i ( t ) } { \mathrm { d } t } + R i ( t ) = x ( t )
$$

LR一阶电路系统的输入-输出关系，可由一阶微分方程描述

---

# 1. 连续LTI系统的时域描述

![](.memoria/images/2d9a45b3a9dda54cd59f82522da5c784945282428dcad530361d9cf78e4f7bb5.jpg)

+
x(t)
-
1H
1F
+
1Ω
2Ω
y(t)
-

LRC电路

输入： $x(t)$ ；输出： $y(t)$

根据电路基本理论，可得：

$$
3 \frac {\mathrm{d} ^ {2} y (t)}{\mathrm{d} t ^ {2}} + 3 \frac {\mathrm{d} y (t)}\mathrm{d} {y (t)} = 2 \frac {\mathrm{d} x (t)}{\mathrm{d} t} \tag {3}
$$

LRC二阶电路系统的输入-输出关系，用由二阶微分方程描述

---

# 1. 连续LTI系统的时域描述

描述不同连续时间系统的数学模型是相似的，其输入-输出关系都可利用微分方程进行描述。

连续时间LTI系统的输入-输出关系可由线性常系数微分方程进行描述

$$
\begin{array}{l} y ^ {(n)} (t) + a _ {n - 1} y ^ {(n - 1)} (t) + \dots + a _ {1} y ^ {\prime} (t) + a _ {0} y (t) \\ = b _ {m} x ^ {(m)} (t) + b _ {m - 1} x ^ {(m - 1)} (t) + \dots + b _ {1} x ^ {\prime} (t) + b _ {0} x (t)) \\ \end{array}
$$

---

## 1. 连续LTI系统的时域描述

连续LTI系统具有线性特性和非时变特性，因此有：

微分特性

若 $x ( t ) \longrightarrow y ( t )$

积分特性

若 $x ( t ) \longrightarrow y ( t )$

则有

$$
\frac { \mathrm { d } x ( t ) } { \mathrm { d } t } \longrightarrow \frac { \mathrm { d } y ( t ) } { \mathrm { d } t }
$$

则有 $\int _ { - \infty } ^ { t } x ( \tau ) \mathrm { d } \tau \longrightarrow \int _ { - \infty } ^ { t } y ( \tau ) \mathrm { d } \tau$

---

【例】已知某连续LTI系统在 $x _ { 1 } ( t )$ 激励下产生的响应为 $y _ { 1 } ( t )$ 试求该系统在 $x _ { 2 } ( t )$ 激励下产生的响应 $y _ { 2 } ( t )$

![](.memoria/images/d4be1bd049e4fe602b3cc7df47a3894843f881cc89ad2637d0a0524ff7fd68f9.jpg)

![](.memoria/images/8fee8e87c202e342f8632c7a86c5e5a1b29f666081b9dd74076397b133d08fc8.jpg)

![](.memoria/images/36ecc3589ab94064ed102ac69440721e9286054124a5a4efa6f15ee22b534649.jpg)

解： $\mathcal { N } x _ { 1 } ( t )$ 和 $| x _ { 2 } ( t )$ 图形可以看得出， $x _ { 2 } ( t )$ 与 $x _ { 1 } ( t )$ 存在以下关系

$$
x _ { 2 } ( t ) = x _ { 1 } ^ { \scriptscriptstyle ( - 1 ) } ( t ) = \int _ { - \infty } ^ { t } x _ { 1 } ( \tau ) \mathrm { d } \tau
$$

因此， $y _ { 2 } ( t )$ 与 $y _ { 1 } ( t )$ 之间也存在同样的关系

$$
y _ { 2 } ( t ) = y _ { 1 } ^ { ( - 1 ) } ( t ) = \int _ { \bar { y } - \infty } ^ { t } y _ { 1 } ( \tau ) \mathrm { d } \tau
$$

---

【例】已知信号 $x_{1}(t) = \mathrm{u}(t) - \mathrm{u}(t - 1)$ 
通过某连续LTI系统的零状态响应为 $y_{1}(t) =$ 
通过某连续LTI系统的零状态响应为

![](.memoria/images/6cea08e3da708f563498cdbc99c8ee34a94116afdb98cc9ea6529ec8f81168d6.jpg)

解： $x_{2}(t) = x_{1}^{(-1)}(t - 1) = \int_{-\infty}^{t - 1}x_{1}(\tau)\mathrm{d}\tau$

$$
y _ {2} (t) = y _ {1} ^ {(- 1)} (t - 1) = \int_ {- \infty} ^ {t - 1} y _ {1} (\tau) \mathrm{d} \tau = \mathrm{u} (t - 2) - \mathrm{u} (t - 3)
$$

$$
y _ {3} (t) = ?
$$

---

![](.memoria/images/8f6e7680e8dbfb1dcd48da4705fdba2ae8c81f9fe83300278c768a0671737210.jpg)

## 2. 离散LTI系统的时域描述

![](.memoria/images/26090ed2e879316cb14f3a8752d14d57b83e531979a85bd57c8821ca8252bb9d.jpg)
3点滑动平均系统

$$
\begin{array} { r } { y [ k ] = \displaystyle \frac { 1 } { 3 } \{ x [ k ] + x [ k - 1 ] + x [ k - 2 ] \} } \\ { ( \sharp \sharp x [ - 2 ] = 0 ~ , ~ x [ - 1 ] = 0 ) } \end{array}
$$

---

# 2. 离散LTI系统的时域描述

不同离散时间系统的数学模型是相似的，都可用差分方程描述。

可以用前向差分方程和后向差分方程描述离散系统，若输入/输出信号是因果信号，一般用后向差分方程。

离散LTI系统一般用线性常系数差分方程描述

$$
\begin{array}{l} a _ {0} y [ k ] + a _ {1} y [ k - 1 ] + \dots + a _ {n - 1} y [ k - n d, a _ {n} y [ k - n ] \\ = b _ {0} x [ k ] + b _ {1} x [ k - 1 ] + \dots + b _ {m - 1} x [ k - - + b _ {m - 1} x [ k - m ] + b _ {m} x [ k - m ] \\ \end{array}
$$

---

# 2. 离散LTI系统的时域描述

离散LTI系统一般用线性常系数差分方程描述

$$
\begin{array}{l} a _ {0} y [ k ] + a _ {1} y [ k - 1 ] + \dots + a _ {n - 1} y [ k - + a _ {n - 1} y [ k - n + 1 ] + a _ {n} y [ k - n + 1 ] \\ = b _ {0} x [ k ] + b _ {1} x [ k - 1 ] + \dots + b _ {m - 1} x [ k - 1 + b _ {m - 1} x [ k - m + 1 ] + b _ {m} x [ k - m + 1 ] \\ \end{array}
$$

或简写成 $\sum_{i=0}^{n} a_i y[k-i] = \sum_{j=0}^{m} b_j x[k-j]$

---

# 2. 离散LTI系统的时域描述

离散LTI系统具有线性特性和非时变特性，因此有:

※ 差分特性

若 $x[k] \longrightarrow y[k]$ 则有 $\nabla x[k] \longrightarrow \nabla y[k]$

※ 求和特性

若 \(x[k] \longrightarrow y[k]\) 则有 \(\sum\_{n=-\infty} x[n] \longrightarrow \sum\_{n=-\infty}

---

【例】已知离散时间LTI系统在 $x _ { 1 } [ k ]$ 激励下产生的响应为 $y _ { \mathrm { 1 } } [ k ]$ 试求该系统在 $x _ { 2 } [ k ]$ 激励下产生的响应 $y _ { 2 } [ k ]$

![](.memoria/images/52e8e797b202af1b3a7b41b4b5f0ea9f6ce94bace5f5c47eb5c5919332f31343.jpg)

![](.memoria/images/225adc7a84cd656000c289640f4ac0f0c6eba47af5fa30009243e67c5b6ec657.jpg)

![](.memoria/images/af3349c340cd429088038bb8b13348a1b4b487bc52d188389280cbc947a8a6fe.jpg)

解：从 $x _ { 1 } [ k ]$ 和 $| x _ { 2 } [ k ]$ 图形可以看得出， $x _ { 2 } [ k ]$ 与 $x _ { 1 } [ k ]$ 存在以下关系

$$
x _ { 2 } [ k ] = \nabla x _ { 1 } [ k ] = x _ { 1 } [ k ] - x _ { 1 } [ k - 1 ]
$$

因此， $y _ { 2 } [ k ]$ 与 $y _ { 1 } [ k ]$ 之间也存在同样的关系

$$
y _ { 2 } [ k ] = \nabla y _ { 1 } [ k ] = y _ { 1 } [ k ] - y _ { 1 } [ k - 1 ] = \{ 1 , 1 , 1 , - 1 , - 1 , - 1 ; k = 1 , 2 , 3 , 4 , 5 , 6 \}
$$

---

# 【例】利用 $M$ 点的滑动平均系统滤除信号噪声。

解： $M$ 点的滑动平均系统的输入-输出关系为（[[证明]]）

$$
y [ k ] = \frac {1}{M} \sum_ {n = 0} ^ {M - 1} x [ k - n ]
$$

原始信号： $s[k] = 5 + 2\cos (0.02\pi k) + (2k)0.9^{k}$

噪声信号： $n[k]$

加噪信号： $x[k] = s[k] + n[k]$

利用M点的滑动平均系统从信号x[k]中滤除噪声信号n[k]

---

【例】利用 $M$ 点的滑动平均系统滤除信号噪声。
![](.memoria/images/b572c1d67050f2b497d54fd14a65c78b8a4b4f525764d14a9519120393a500c7.jpg)

---

# 【例】利用 $M$ 点的滑动平均系统滤除信号噪声。

% Signal Smoothing by Moving Average Filter


N = 201;
n = 1.0*rand(1,N)-0.5;
k=0:N-1;
s=2*k.*(0.9.^k)+2
x=s+n;
subplot(2,1,1);
plot(k,n,'k-',k,s,'b--',k,x,'m-');
xlabel('Time index k'); legend('n[k]','s[k]','x[k]');
M=5; b=ones(M,1)/M; a=[1];
y=filter(b,a,x);
subplot(2,1,2);
plot(k,s,'b-',k,y,'r-');
xlabel('Time index k'); legend('s[k]','y[k]');


---

# 目录

信号的时域分析

√ 连续时间基本信号

系统的时域分析

√ 线性非时变系统的时域描述
√ 连续LTI系统响应的时域分析
√冲激响应表示的连续系统特性

---

# 连续LTI系统响应的时域分析

![](.memoria/images/0d66c10a81d0d1fa70f3b059b6d217864c36fa099e0a84a0267d218525144ebe.jpg)

```mermaid
graph LR
  A["输入信号x(t)"] --> B["连续LTI系统"]
  B --> C["输出信号y(t)"]
```

$\spadesuit$ 基于求解线性常系数微分方程的方法
$\spadesuit$ 基于零输入响应与零状态响应的方法
$\diamond$ 连续LTI系统的时域特性—冲激响应

---

## 1. 基于求解线性常系数微分方程的方法

连续LTI系统可由线性常系数微分方程描述

$$
\begin{array} { c } { { y ^ { ( n ) } ( t ) + a _ { n - 1 } y ^ { ( n - 1 ) } ( t ) + \cdots + a _ { 1 } y ^ { \prime } ( t ) + a _ { 0 } y ( t ) } } \\ { { \ } } \\ { { = b _ { m } x ^ { ( m ) } ( t ) + b _ { m - 1 } x ^ { ( m - 1 ) } ( t ) + \cdots + b _ { 1 } x ^ { * } ( t ) + b _ { 0 } x ( t ) } } \end{array}
$$

微分方程的全解由齐次解 $y _ { \mathrm { h } } ( t )$ 和特解 $y _ { \mathrm { p } } ( t )$ 组成

$$
y ( t ) = y _ { \mathrm { h } } \left( t \right) + y _ { \mathrm { p } } \left( t \right)
$$

√齐次解 $y _ { \mathrm { h } } ( t )$ 的形式由微分方程对应的特征根确定

✓特解 $y _ { \mathrm { p } } ( t )$ 的形式由方程右边激励信号的形式确定

---

# 1. 基于求解线性常系数微分方程的方法

[例] 已知描述某连续LTI系统的微分方程为

$$
y ^ {\prime \prime} (t) + 6 y ^ {\prime} (t) + 8 y (t) = x (t), t > 0
$$

初始条件 \( y(0^{+})=1, y'(0^{+})=2 \) ，输入信号 \( x(t)=\mathrm{e}^{-t}\mathrm{u}(t) \) ，求全解 \( y ( t ) 。

解：（1）确定齐次方程 $y''(t) + 6y'(t) + 8y(t) = 0$ 的齐次解 $y_{\mathrm{h}}(t)$ 的形式

特征方程为 $s^2 + 6s + 8 = 0$

特征根为 $s_1 = -2, s_2 = -4$

齐次解 $y_{\mathrm{h}}(t)$ $y_{\mathrm{h}}(t)=A\mathrm{e}^{-2t}+B\mathrm{e}^{-4t}$

---

# 1. 基于求解线性常系数微分方程的方法

[例] 已知描述某连续LTI系统的微分方程为

$$
y ^ {\prime \prime} (t) + 6 y ^ {\prime} (t) + 8 y (t) = x (t), t > 0
$$

初始条件 $y(0^{+})=1, y'(0^{+})=2$ ，输入信号 $x(t)=\mathrm{e}^{-t}}u(t)$ ，求全解 $y(t)$ 。

解: (2) 求微分方程 $y''(t)+6y'(t)+8y(t)=x(t)$ 的特解: 由输入 $x(t)$ 的形式, 设方程的特解为

$$
y _ {\mathrm{p}} (t) = C \mathrm{e} ^ {- t} \quad t > 0
$$

将特解带入原微分方程即可求得待定系数 $C = 1 / 3$ 。

---

## 1. 基于求解线性常系数微分方程的方法

[例]已知描述某连续LTI系统的微分方程为

$$
y " ( t ) + 6 y " ( t ) + 8 y ( t ) = x ( t ) , t > 0
$$

初始条件 ${ \bf \nabla } \cdot { \bf \boldsymbol { y } } ( 0 ^ { + } ) { = } 1 , { \bf \nabla } { \bf { \boldsymbol { y } } } ^ { \prime } ( 0 ^ { + } ) { = } 2 .$ 输入信号 $\mathtt { \Delta } x ( t ) { \mathrm { = } } \mathrm e ^ { - 1 } \mathrm { \ u { u } } ( t )$ ，求全解y(t)。

解:(3) 求微分方程的全解

$$
\begin{array} { c } { { y ( t ) = y _ { \mathrm { h } } ( t ) + y _ { \mathrm { p } } ( t ) = A \mathrm { e } ^ { - 2 t } + B \mathrm { e } ^ { - 4 t } + \mathrm { e } ^ { - t } / 3 } } \\ { { y ( 0 ^ { + } ) = A + B + 1 / 3 = 1 } } \\ { { y ^ { \prime } ( 0 ^ { + } ) = - 2 A - 4 B - 1 / 3 = 2 } } \\ { { y ( t ) = \displaystyle \frac { 5 } { 2 } \mathrm { e } ^ { - 2 t } - \displaystyle \frac { 1 1 } { 6 } \mathrm { e } ^ { - 4 t } + \displaystyle \frac { 1 } { 3 } \mathrm { e } ^ { - t } , t > 0 } } \end{array}
$$

---

# 1. 基于求解线性常系数微分方程的方法

# 基于求解常系数微分方程的方法不足之处

若输入信号发生变化，须全部重新求解
若初始条件发生变化，须全部重新求解
若微分方程激励项较复杂，则难以处理
难以体现信号与LTI系统的内在作用机理

---

# 2. 基于零输入响应与零状态响应的方法

根据LTI系统的线性特性，将系统响应看作是由系统的初始状态与输入信号分别作用于系统而产生的响应之叠加。

![](.memoria/images/42a10490411914152f07bbbb126b0f4a3ed4ac02bffd84ecd0af1e6dd0333760.jpg)

```mermaid
graph LR
  A["输入信号 x(t)"] --> B["连续LTI系统"]
  B --> C["零输入响应 y_i(t)"]
  C --> D["零状态响应 y_zs(t)"]
```

完全响应 $y(t) =$ 零输入响应 $y_{\mathrm{zi}}(t) +$ �入响应 $y_{\mathrm{ts}}(t)$

---

# 2. 基于零输入响应与零状态响应的方法

# 零输入响应

输入信号为零，仅由系统的初始状态单独作用于系统而产生的响应称为零输入响应，记为 $y_{zi}(t)$ 。

![](.memoria/images/4c68f6d4df271b7e07b4253dce2299be16747af0c12b3bcf0b743b6f2e000a48.jpg)

R
C
e

电容放电系统

---

# 2. 基于零输入响应与零状态响应的方法

# 零输入响应

输入信号为零，仅由系统的初始状态单独作用于系统而产生的响应称为零输入响应，记为 $y_{zi}(t)$ 。

系统没有外部的输入，只有电容的初始储能。

![](.memoria/images/2fbaa8df46d067f71433b4f7028d1c8a2342f09963f541de00167665e6939ea5.jpg)

R
C

电容放电系统

---

## 2. 基于零输入响应与零状态响应的方法

## 零输入响应

描述连续LTI系统的线性常系数微分方程为

$$
\begin{array} { c } { { y ^ { ( n ) } ( t ) + a _ { n - 1 } y ^ { ( n - 1 ) } ( t ) + \cdots + a _ { 1 } y ^ { \ast } ( t ) + a _ { 0 } y ( t ) } } \\ { { = b _ { m } x ^ { ( m ) } ( t ) + b _ { m - 1 } x ^ { ( m - 1 ) } ( t ) + \cdots + b _ { 1 } x ^ { \ast } ( t ) + b _ { 0 } x ( t ) } } \\ { { \nmid \lambda x ( t ) = 0 } } \end{array}
$$

当输

$$
y ^ { ( n ) } ( t ) + a _ { n - 1 } y ^ { ( n - 1 ) } ( t ) + \cdots + a _ { 1 } y ^ { \prime } ( t ) + a _ { 0 } y ( t ) = 0
$$

上式为齐次方程，因此零输入响应具有齐次解的形式

---

## 2. 基于零输入响应与零状态响应的方法

## 零状态响应

初始状态为零，仅由系统的外部信号x(t)产生的响应称为系统的零状态响应，用 $y _ { \mathrm { z s } } ( t )$ 表示。

电容的初始储能为零，仅由外部输入作用而产生的输出。

![](.memoria/images/272806f29c73c747c96be25e9f17ca152c79f07f48d1e0e0101705a96e2020c1.jpg)
屯容充电系统

![](.memoria/images/9307ecf94cb74eba760dbe1e8c5b61da79b15b362e83ab85220b31ecc195c9b0.jpg)
电容电压示总图

---

# 2. 基于零输入响应与零状态响应的方法

# 零状态响应分析方法

(1) 输入信号 $x(t)$ 表示为单位冲激信号 $\delta(t)$ 的线性组合
(2) 分析 $\delta(t)$ 作用于LTI系统的零状态响应—冲激响应 $h(t)$
(3) 利用LTI系统的特性，即可得系统的零状态响应 $y_{\mathrm{zs}}(t)$

---

## 2. 基于零输入响应与零状态响应的方法

## 零状态响应

![](.memoria/images/46114f75587513e9dae379d112164e086ff213ad36529a46597a1cd8403a7a99.jpg)

---

# 2. 基于零输入响应与零状态响应的方法

系统响应 $y(t)=$ 零输入响应 $y_{zi}(t)+$ 零状态响应 $y_{zs}(t)$

![](.memoria/images/cbe46b07a554115df551029e05f342391d836f6cc74788963a999e7658dcfe6e.jpg)

求解齐次微分方程

![](.memoria/images/c65713676611c2203cadd9c1d8493eb481ac40125ab3930eafb5a156c2b876e7.jpg)

$$
y _ {z s} (t) = x (t) * h (t)
$$

信号与系统作用机理

---

# 2. 基于零输入响应与零状态响应的方法

※ 连续LTI系统的零输入响应 $y_{\mathrm{zi}}(t)$
※ 连续LTI系统的单位冲激响应 $h(t)$
※ 连续LTI系统的零状态响应 $y_{\mathrm{zs}}(t)$

---

# 连续LTI系统的零输入响应

输入信号为零，仅由系统的初始状态单独作用而产生的响应称为零输入响应，记为 $y_{\mathrm{zi}}(t)$ 。

数学模型:

$$
y ^ {(n)} (t) + a _ {n - 1} y ^ {(n - 1)} (t) + \dots + a _ 11111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111110
$$

---

# 连续LTI系统的零输入响应

# 求解过程

1. 求出微分方程对应的特征根
2. 根据特征根确定零输入响应的形式
3. 代入系统的初始状态，解出待定系数

---

## 连续LTI系统的零输入响应

零输入响 $\dot { \operatorname { W } } \dot { \boldsymbol { y } } _ { \mathrm { z i } } ( t )$ 的形式

(1) 特征根出现不等实根 $s _ { 1 } , s _ { 2 } , . . . , s _ { n }$

$$
y _ { \mathrm { z i } } ( t ) = K _ { \mathrm { l } } \mathrm { e } ^ { s _ { 1 } t } + K _ { 2 } \mathrm { e } ^ { s _ { 2 } t } + \cdots + K _ { n } \mathrm { e } ^ { s _ { n } t }
$$

(2) 特征根出现相等实根 $s _ { 1 } { = } s _ { 2 } { = } . . . { = } s _ { n } { = } s$

$$
y _ { \mathrm { z i } } ( t ) = K _ { \mathrm { l } } \mathrm { e } ^ { s t } + K _ { \mathrm { 2 } } t \mathrm { e } ^ { s t } + \cdots + K _ { n } t ^ { n - 1 } \mathrm { e } ^ { s t }
$$

(3) 特征根出现成对共轭复根 $s _ { i } = \sigma _ { _ i } \pm \mathrm { j } \omega _ { { i } }$

$$
y _ { \mathrm { z i } } ( t ) = \mathrm { e } ^ { \sigma _ { i } t } ( K _ { 1 } \cos { \omega _ { i } t } + K _ { 2 } \sin { \omega _ { i } t } )
$$

---

# 【例】已知描述某连续LTI系统的微分方程为

$$
y ^ {\prime \prime} (t) + 6 y (t) + 6 y (t) + 8 y (t) = x (t), \quad t > 0
$$

初始状态 $y(0^{-})=1, y'(0^{-})=2$ ，求零输入响应 $y_{zi}(t)$ 。

解：特征方程为 $s^2 + 6s + 8 = 0$

特征根为

$$
s _ {1} = - 2, s _ 2
$$

(两不等实根)

$$
y _ {z i} (t) = K _ 1 = 0
$$

$$
y (0 ^ {-}) = y _ {\mathrm{zi}}{y (0 ^ {-}) = y _ {\mathrm{zi}} (0 ^ {-}) = K _ {1} + K _ {2} = 1};
$$

$$
y ^ {\prime} (0 ^ {-}) = y _ {\mathrm{zi}} ^ {\prime} (0 ^ {-}) = - 2 K _ {1} - 4 K _ {2} = 2
$$

---

【例】已知描述某连续LTI系统的微分方程为

$$
y " ( t ) + 6 y " ( t ) + 8 y ( t ) = x ( t ) , t > 0
$$

初始状态 $\scriptstyle \gamma ( 0 ^ { - } ) = 1 , \gamma ^ { \prime } ( 0 ^ { - } ) = 2$ ，求零输入响应 $y _ { \mathrm { \Omega / i } } \left( t \right)$ U

解：特征方程为

$$
s ^ { 2 } + 6 s + 8 = 0
$$

特征根为

$$
s _ { 1 } = - 2 , s _ { 2 } = - 4
$$

(两不等实根)

$$
y _ { \gamma _ { \mathrm { i } } } ( t ) = K _ { 1 } \mathrm { e } ^ { - 2 t } + K _ { 2 } \mathrm { e } ^ { - 4 t }
$$

$$
y ( 0 ^ { - } ) { = } y _ { \mathrm { z i } } ( 0 ^ { - } ) { = } K _ { 1 } { + } K _ { 2 } { = } 1 ;
$$

$$
y ^ { \prime } ( 0 ^ { - } ) { = } y ^ { \prime } { _ { z \mathrm { i } } ( 0 ^ { - } ) } = - 2 K _ { 1 } { - } 4 K _ { 2 } { = } 2
$$

---

# 【例】已知描述某连续LTI系统的微分方程为:

$$
y ^ {\prime \prime} (t) + 4 y ^ {\prime} (t) + 4 y (t) = 3 x (t), t > 0
$$

初始状态为 $y(0^{-})=2,\quad y'(0^{-})=-1$ ，求零输入响应 $y_{\mathrm{zi}}(t)$ 。

解: 特征方程为

特征根为

$$
s ^ {2} + 4 s + 4 = 0
$$

$$
s _ {1} = s _ {2} = - 2
$$

(两相等实根)

$$
y _ {\mathrm{zi}} (t) = K _ {1} \mathrm{e} ^ {- 2 t} + K _ {2} t \mathrm{e} ^ {- 2 t}
$$

---

# 2. 基于零输入响应与零状态响应的方法

# 目录

√ 连续LTI系统零输入响应 $y_{zi}(t)$
√※ 连续LTI系统的冲激响应 $h(t)$
√※ 连续LTI系统零状态响应 $y_{\mathrm{zs}}(t)$

---

# 连续LTI系统的冲激响应

在系统初始状态为零的条件下，以冲激信号 $\delta(t)$ 激励系统所产生的输出响应。

![](.memoria/images/d120d196b3c3de4163bc243e8179caa808fa10d8936172eaa1a5444336c8c398.jpg)

```mermaid
graph LR
  A["δ(t)"] --> B["连续LTI系统"]
  B --> C["h(t)"]
```

系统的冲激响应 $h(t)$ 反映了连续LTI系统的时域特性。

其只与系统本身特性有关，而与系统的输入和输出无关。

---

## 连续LTI系统的冲激响应

## 理工AI助教 信号与系统

12/25 10:39

为何引入系统的冲激响应？

![](.memoria/images/6063878f0f8efe8a42ee490af6e2b92967e1343ad1f0a8a03b1539730f79849a.jpg)

## 一、求解零状态响应

在连续时间线性非时变系统中，为求解零状态响应，必须知道系统的冲激响应。因为零状态响应等于输入信号和系统冲激响应的卷积。

## 二、描述系统特性

冲激响应能反映系统的时域特性。不同的系统，其冲激响应不同，通过冲激响应可以区分不同的系统。

冲激响应与系统的因果性、稳定性等特性相关。例如，通过冲激响应是否满足绝对可积的条件，可以判断系统是否稳定

---

## 连续LTI系统的冲激响应

若描述连续LTI系统的线性常系数微分方程为

$$
\begin{array} { c } { { y ^ { ( n ) } ( t ) + a _ { n - 1 } y ^ { ( n - 1 ) } ( t ) + \cdots + a _ { 1 } y ^ { \prime } ( t ) + a _ { 0 } y ( t ) } } \\ { { = b _ { m } \underline { { { x ^ { ( m ) } ( t ) } } } + b _ { m - 1 } x ^ { ( m - 1 ) } ( t ) + \cdots + b _ { 1 } x ^ { \prime } ( t ) + b _ { 0 } x ( t ) } } \end{array}
$$

则连续LTI系统的冲激响应h(t)应满足

$$
= \frac { h ^ { ( n ) } \left( { \iota } \right) + } { b _ { m } \delta ^ { ( m ) } \left( { \iota } \right) + b _ { m - 1 } \delta ^ { ( m - 1 ) } \left( { \iota } \right) + \cdots + b _ { 1 } \delta ^ { \prime } \left( { \iota } \right) + a _ { \circ } h \left( { \iota } \right) }  \\ { = \underbrace { \frac { h ^ { ( n ) } \left( { \iota } \right) + } { \left( { \iota } \right) + { \iota } } \frac { h ^ { ( n - 1 ) } \left( { \iota } \right) + \cdots + { \iota } _ { + } h ^ { \prime } \left( { \iota } \right) + a _ { \circ } h \left( { \iota } \right) } } _ { \underline { { \mathrm { { L } } } } \underline { { \tau } } } } \\ { = \underbrace { \mathrm { { L } } { \iota } } _ { \underline { { \tau } } } \delta \mathrm { { { I } } } { \mathrm { { L } } } , } & { \delta ( t ) \mathcal { K } { \mathrm { { L } } } \underline { { { \mathrm { 4 } } } } \underline { { { \mathrm { 4 } } } } \underline { { { \mathrm { 4 } } } } \underline { { { \mathrm { 4 } } } } \underline { { { \mathrm { 4 } } } } \overline { { { \mathrm { 4 } } } } \overline { { { \mathrm { 4 } } } } \overline { { { \mathrm { 4 } } } } \overline { { { \mathrm { 4 } } } } \overline { { { \mathrm { 4 } } } } \overline { { { \mathrm { 4 } } } } \overline { { { \mathrm { 4 } } } } \overline { { { \mathrm { 4 } } } } \overline { { { \mathrm { 4 } } } } \overline { { { \mathrm { 4 } } } } \overline { { { \mathrm { 4 } } } } \overline { { { \mathrm { 4 } } } } \overline { { { \mathrm { 4 } } } } \overline { { { \mathrm { 4 } } } } \overline { { \mathrm { 4 } } } \overline { { \mathrm { 4 } } } \overline { { \mathrm { 4 } } } \overline { { \mathrm { 4 } } } \overline { { \mathrm { 4 } } } \overline { { \mathrm { 4 } } } } \overline   \mathrm
$$

---

# 连续LTI系统的冲激响应

【例】描述某连续LTI系统的微分方程为 $y'(t)+3y(t)=2x(t),\quad t>0$ 试求该系统的微分方程。

分析：当系统输入信号 $x(t)$ 为 $\delta(t)$ ，输出信号 $y(t)$ 则为 $h(t)$ 描述系统的微分方程为

$$
h ^ {\prime} (t) + 3 h (t) = 2 \delta (t)
$$

当 $t > 0$ 时, $\delta \left( t\right)  = 0$ ,描述系统的微分方程为

$$
h ^ {\prime} (t) + 3 h (t) = 0
$$

---

# 连续LTI系统的冲激响应

【例】描述某连续LTI系统的微分方程为 \( y'(t) + 3y(t) = 2x(t), \quad t > 0 试求系统的冲激响应。

如何确定齐次解的待定系数？

将齐次解代入微分方程 $h^{\prime}(t) + 3h(t) = 2\delta (t)$

使方程两边同类项平衡，求出待定系数，得到 $h(t)$ 。

---

```latex
解: $h ^ { \prime } ( \iota ) + 3 h ( \iota ) = 2 \delta ( \iota )$
特征根 $s = \widehat { - 3 }$ (h(t) = Ae−3 tu(t)
代入微分方程 $h ^ { \prime } ( \iota ) + 3 h ( \iota ) = 2 \delta ( \iota )$
$\begin{array} { r } { [ A \textrm { e } ^ { - 3 \iota } \mathsf { u } \left( t \right) ] ^ { \prime } + 3 A \textrm { e } ^ { - 3 \iota } \mathsf { u } \left( t \right) = 2 \delta \left( t \right) } \end{array}$
$- 3 A \mathrm { e } ^ { - 3 t } \mathrm { u } \left( t \right) + 4 \delta \left( t \right) + 3 A \mathrm { e } ^ { - 3 t } \mathrm { u } \left( t \right) = 2 \delta \left( t \right)$
Aδ(t) = 2 δ(t) A=2
h(t)=2e−3tu(t)
```

【例】描述某连续LTI系统的微分方程为

$\boxed { y ^ { * } ( t ) + 3 y ( t ) = 2 x ( t ) , t > 0 }$ 试求系统的冲激响应。

---

若 \( y'(t) + 3y(t) = 2x(t) + x'(t) \)，\( t > 0 \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \ \

$$
h ^ {\prime} (t) + 3 h (t) = 2 \delta (t) + \delta^ {\prime}
$$

特征根s=-3，如果仍设 $h(t)=A\mathrm{e}^{-3t}\mathrm{u}(t)$

代入 $h'(t)+3h(t)=2\delta(t)+\delta'(t)$ 得到：

$A\delta(t)=2\delta(t)+\delta'(t)$ 方程两端无法平衡!

若使其平衡， $h(t)$ 需要加上 $\mathrm{u}(t)$ 的导数项，即 $\delta(t)$

$$
h (t) = A \mathrm{e} ^ {- 3 t} \mathrm{u} (t) + B \delta (t) + B \delta (t))
$$

---

若 $y'(t) + 3y(t) = 2x(t) + x'(t)$ ， $t > 0$ 则冲激响应有何变化？

$$
h (t) = A \mathrm{e} ^ {- 3 t} \mathrm{u} (t) + B \delta (t)
$$

代入 $h'(t) + 3h(t) = 2\delta (t) + \delta '(t)$

则 $[A\mathrm{e}^{-3t}\mathrm{u}(t) + B\delta (t)]' + 3[A\mathrm{e}^{-3t}\mathrm{u}(t) + B\delta (t)] = 2\delta (t) + \delta '(t)$

$$
A \delta (t) + 3 B \delta (t) + B \delta^ {\prime} (t) = 2 \delta (t) + \delta^ {\prime} (t)
$$

解得A=-1, B=1

$$
h (t) = - \mathrm{e} ^ {- 3 t} \mathrm{u} (t) + \delta (t)
$$

可见冲激响应的形式要根据微分方程的情况设定

---

# 连续LTI系统的冲激响应

连续LTI系统的冲激响应 $h(t)$ 满足微分方程

$$
h ^ {(n)} (t) + a _ {n - 1} h ^ {(n - 1)} (t) + \dots + a _ {1} h ^ {\prime} (t) + a _ 1 t) = 0
$$

$$
= b _ {m} \delta^ {(m)} (t) + b _ {m - 1} \delta^ {(m - 1)} (t) + \dots + b _ {1} \delta^ {\prime} (t) + b _ {0} \delta (t)
$$

(1) 当 $n > m$ 时(假设特征根为不等实根)

$$
h (t) = (\sum_ {i = 1} ^ {n} K _ {i} \mathrm{e} ^ {s _ {i} t}) \mathrm{u} (t)
$$

(2) 当 $n \leq  m$ 时, $h\left( t\right)$ 应含有冲激及其高阶导数

---

## 连续LTI系统的冲激响应

连续LTI系统的冲激响应h(t)满足微分方程

$$
{ \begin{array} { r } { h ^ { ( n ) } ( \iota ) + a _ { n - 1 } h ^ { ( n - 1 ) } ( \iota ) + \dots + a _ { 1 } h ^ { \ast } ( \iota ) + a _ { \mathfrak { o } } h ( \iota ) } \\ { = b _ { m } \delta ^ { ( m ) } ( \iota ) + b _ { m - 1 } \delta ^ { ( m - 1 ) } ( \iota ) + \dots + b _ { 1 } \delta ^ { \ast } ( \iota ) + b _ { 0 } \delta ( \iota ) } \end{array} }
$$

$$
h ( t ) = ( \sum _ { i = 1 } ^ { n } K _ { i } \mathrm { e } ^ { s _ { i } t } ) \mathrm { u } ( t ) + \sum _ { j = 0 } ^ { m - n } \ A _ { j } \delta _ { \cdot \cdot } ^ { ( j ) } ( t )
$$

由微分方程的特征根确定u(t)前的指数形式（假设为不等实根)

由微分方程δ(t)的最高阶导数与h(t)的最高阶导数确定 $8 ^ { \circ } \mathcal { H } ( 1 )$ 项。

---

# 2. 基于零输入响应与零状态响应的方法

# 目录

√ 连续LTI系统零输入响应 $y_{zi}(t)$
√ 连续LTI系统的冲激响应 $h(t)$
√ 连续LTI系统零状态响应 $y_{\mathrm{ZS}}(t)$

---

# 连续LTI系统的零状态响应

若输入信号为 \( x(t) \) ，连续时间LTI系统的冲激响应为 \( h(t) \) ，则系统的零状态响应 \( y\_{\mathrm{zs}}

$$
y _ {z s} (t) = x (t) * h (t) = \int_ {- \infty} ^ {\infty} x (\tau) h (t - \tau) \text {卷积})))
$$

由此可见，连续LTI系统的零状态响应是输入信号与系统冲激响应的卷积积分，此揭示了信号与LTI系统在时域的内在作用机理。

---

# 信号卷积积分的计算

解析方法:

直接按照卷积积分的表达式进行计算

$$
y (t) = x (t) * h (t) = \int_ {- \infty} ^ {\infty} x (\tau) h (t - \tau) \mathrm{d} \tau
$$

若信号 $x(t)$ 与 $h(t)$ 可用解析函数式表达，则可以利用解析方法来计算卷积积分。

---

【例】计算 $x ( t ) ^ { \ast } h ( t ) , x \Big ( t ) = { \mathrm e } ^ { - t } { \mathrm u } ( t ) , \Big ( \underbrace { h ( t ) = \mathrm u ( t ) } _ { \displaystyle \sqrt { \mathrm { ~ e ~ n ~ e ~ } } }$

解：由卷积定义

$$
\begin{array}{c} \begin{array} { r l } { x ( t ) * h ( \underline { { t } } ) = \displaystyle \int _ { - \infty } ^ { \infty } } & { { } x ( \tau ) \cdot \underbrace { h ( t - \tau ) } _ { = \underline { { \tau } } } \mathrm { d } \tau } \\ { = \displaystyle \int _ { - \infty } ^ { \infty } } & { { } \mathrm { e } ^ { - \tau } \mathbf { u } ( \tau ) \cdot \mathbf { u } ( t - \tau ) \mathrm { d } \tau } \end{array} \qquad \Longrightarrow  \end{array}
$$

由 $\mathrm { u } ( \tau ) \mathrm { u } ( t - \tau )$ 得到

$$
= \left\{ \begin{array} { l l } { \displaystyle \int _ { 0 } ^ { t } \ e ^ { - \tau } \mathrm { d } \tau = \underbrace { 1 - \mathrm { e } ^ { - \tau } , } _ { \displaystyle t < 0 } , } \end{array} \right.
$$

由此可得 $x ( t ) ^ { * } h ( t ) = ( 1 - \mathrm { e } ^ { - t } ) \mathsf { u } ( t )$

---

# 【例】计算 $x(t)*h(t), x(t) = 2\mathrm{e}^{-2t}\mathrm{u}(t))$

解： $2\mathrm{e}^{-2t}\mathrm{u}(t)*3\mathrm{e}^{-t}\mathrm{u}}}}{u}^{2}$

$$
= \int_ {- \infty} ^ {+ \infty} 2 \mathrm{e} ^ - 2 \tau
$$

$$
= \left\{ \begin{array}{l l} 6 \int_ {0} ^ {t} \overline {{\mathrm{e}}} ^ {- 2 \tau} \mathrm{e} ^ {- (t - \tau)} \mathrm{d} \tau , \quad t > 0 \\ 0, \quad t <   0 \end{array} \right. = 6 (\mathrm{e} ^ {- t} - \mathrm{e} ^ {- 2 t}) \mathrm{u} (t)
$$

$$
\boxed \mathrm{e} ^ {\alpha t} \mathrm{u} (t) * \mathrm{e} ^ \beta = 0
$$

---

## 信号卷积积分的计算

图形方法: $y ( t ) = x ( t ) * h ( t ) = \int _ { - \infty } ^ { \infty } x ( \tau ) h ( t - \tau ) \mathrm { d } \tau$ 图形法计算卷积积分的步骤：

(1)将x(t)和h(t)中的自变量由t改为τ;

(2)将其中一个信号翻转得h(-τ)，再平移t得到h(t一τ);$h ( \tau ) \xrightarrow { \frac { \# \# \mathcal { H } } { \# \mathcal { H } } } h ( - \tau ) \xrightarrow { \# \# \mathcal { H } } h ( - ( \tau - \iota ) ) = h ( \iota - \tau )$

(3) 将x(t)与h(t-τ)相乘，对乘积后信号进行积分。

(4)不断改变平移量t，分别计算x(t) h(t=)的积分。

---

![](.memoria/images/6e0fb3591d5e3acb02d7b4bc9267d0df1d425ff0126dfb6630f8c5d7bd9a63b7.jpg)

【例】计算 $y ( t ) = x ( t ) ^ { * } h ( t )$ 。

$$
y ( t ) = \int _ { - \infty } ^ { \infty } x ( \tau ) h ( t - \tau ) \mathrm { d } \tau
$$

解：

![](.memoria/images/ca768d2078479774fb61d272994d9ad792e6819a553810a8821035524d989be0.jpg)

![](.memoria/images/65169a3a856efeed4b070b307fece659a5b9ff5f516e77c4f2db199dbceecb7a.jpg)

![](.memoria/images/bc1684e8141910a92e9ed19635e98632336ff1b2060055ce83739a29f476bc72.jpg)

![](.memoria/images/68c5d3040b05136c2f16155f0783de75cadb99f0bcca6136b5e0e8ce65c73506.jpg)

---

【例】计算 $y(t) = x(t) * h(t)$ 。

$$
y (t) = \int_ {- \infty} ^ {\infty} x (\tau) h (t - \tau) \mathrm{d} \tau
$$

解：

![](.memoria/images/fea35b044fe1a7be49f5cc9e2d72393121f8bc4d8794ad9a1ae8a4cfff5de868.jpg)

| \(\tau\) | \(x(\tau)\) |
| --- | --- |
| 0 | 1 |
| 2 | 1 |

![](.memoria/images/b5e88763555a1d52d3a5eb8a45d69ac94192f5ce36fcde68c47762815ecb3221.jpg)

| \(\tau\) | \(h(\tau)\) |
| --- | --- |
| 0 | 1 |
| 1 | 1 |
| 1 | 0 |

![](.memoria/images/1fccaff94669e0a3b6ca64e01ba9411c1923322397db76853809a48eb5e71c4e.jpg)

| \(\tau\) | \(h(-\tau)\) |
| --- | --- |
| -1 | 0 |
| 0 | 1 |

![](.memoria/images/0336ed27db1060034c8f146432f1911b1e2df202e9af013a14177efdb74438dd.jpg)

| \(\tau\) | \(h(t-\tau)\) |
| --- | --- |
| -1 | 0 |
| 0 | 1 |
| 1 | 0 |

(2) $0 \leq t < 1$

![](.memoria/images/ee62d33b22c1576003f7423800333fe89253f4fe8c4bfc995251c330ac8b4780.jpg)

| \(\tau\) | \(h(t-\tau)\) |
| --- | --- |
| \(-1\) | 1 |
| 0 | 1 |
| 2 | 1 |

$$
\begin{array}{l} y (t) = \int_ {- \infty} ^ {\infty} x (\tau) h (t - \tau) \mathrm{d} \tau \\ = \int_ {0} ^ {t} 1 \times 1 \mathrm{d} \tau = t \\ \end{array}
$$

---

【例】计算 $y(t) = x(t) * h(t)$ 。

$$
y (t) = \int_ {- \infty} ^ {\infty} x (\tau) h (t - \tau) \mathrm{d} \tau
$$

解：综上可得：

![](.memoria/images/a0920d3b976d9070447fe702a20775a869e7e56edd4d2b6aad90e0b1e147a2c6.jpg)

两不等宽矩形的卷积为等腰梯形，下底为两信号宽度之和，上底为两信号宽度之差，高为两信号最大重合时的面积。

---

## 信号卷积积分的性质

(1)交换律： $x _ { 1 } ( t ) \ast x _ { 2 } ( t ) = \underline { { x _ { 2 } ( t ) } } \ast \underline { { x _ { 1 } ( t ) } }$

(2)分配律： $[ x _ { 1 } ( t ) + x _ { 2 } ( t ) ~ ] ^ { * } x _ { 3 } ( t ) = x _ { 1 } ( t ) ^ { * } x _ { 3 } ( t ) + x _ { 2 } ( t ) ^ { * } x _ { 3 } ( t )$

(3)结合律： $[ x _ { 1 } ( t ) ^ { * } x _ { 2 } ( t ) \ : ] ^ { * } x _ { 3 } ( t ) = x _ { 1 } ( t ) ^ { * } [ \ : x _ { 2 } ( t ) ^ { * } \ : x _ { 3 } ( t ) \ : ]$

---

# 信号卷积积分的性质

# ※ 平移特性:

若 $x_{1}(t)*x_{2}(t) = y(t)$

则 \( {x}\_{1}\left( {t - {t}\_{1}}\right)  \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \*\* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \*  \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \* \*\*\*(t - t\_1 - t\_2)

$$
x _ {1} (t - 2) * x _ {2} (t - 2 \times 2 = 0
$$

$$
\underline {{x (t) * \delta (t) = x (t)}}
$$

$$
x (t) * \delta \left(t - t _ {0}\right) = x (t - t _ {0}) \delta_ {t}) \delta_ {t})
$$

$$
x (t - t _ {1}) * \delta (t - t _ {2}) = x (t - t _ {1})
$$

---

# 信号卷积积分的性质

※ 等效特性: $x_{1}(t)*x_{2}(t)=x_{1}^{(-1)}(t)*x_{2}^{(-1)}(t)=x_{1}^{(-1)}(t)*x_{2}^{(-1)}(t)$

※ 微分特性:

若 $x(t)*h'(t) = y'(t)$ ，则 $x^{\prime}(t)*h(t) = x(t)*h^{\prime}(t) = y^{\prime}(t)$

$$
x (t) * \delta (t) = x (t) \longrightarrow x (t) * \delta^ {\prime} (t) = x ^ {\prime} (t)
$$

※ 积分特性:

若 $x(t)*h(t) = y(t)$ ，则 $x^{(-1)}(t)*h(t) = x(t)*h^{(-1)}(t) = y^{(-1)}(t)$

$$
x (t) * \delta (t) = x (t) \quad \longrightarrow x (t) * \mathrm{u} (t) = \int_ {\infty} ^ {t} x (\tau) \mathrm{d} \tau = x ^ {(- 1)} (t)
$$

---

【例】计算信号 $x_{1}(t)$ 与 $\widetilde{x}_2(t)$ 当 $T = 2$ 和 $T = 1$ 时的卷积。

![](.memoria/images/c81ae8dc652f1f9173a1c389dd21b200c6350d8d082c3d973c39c5bb71131f14.jpg)

| t | x(t) |
| --- | --- |
| -1 | 0 |
| 0 | 1 |
| 1 | 0 |

三角波

![](.memoria/images/75ac14a7f01143d7df6721dc5adacb069fc74c3b42c5ae21b8fa57986196225e.jpg)

x̃₂(t)
(1)
- T 0 T
t

周期冲激串信号

解：周期冲激串信号 $\tilde{x}_{2}(t)=\cdots+\delta(t+T)+\delta(t)+\delta(t-T)+\cdots$

利用卷积的平移特性 $x(t)*\delta (t - T) = x(t - T)$

求出三角波分别与 $\widetilde{x}_2(t)$ 中各冲激信号的卷积，利用卷积分配律将各个卷积结果相加即可。

---

【例】计算信号 $x_{1}(t)$ 与 $\widetilde{x}_2(t)$ 当 $T = 2$ 和 $T = 1$ 时的卷积。

![](.memoria/images/ff4160e5032dfd1f0eb7edde2c91ed7b537b796bf4dfff1b8ea4407d8fcea087.jpg)

| t | x(t) |
| --- | --- |
| -1 | 0 |
| 0 | 1 |
| 1 | 0 |

三角波

![](.memoria/images/1218bcf25ae169a0cbdd82c796d30ad0d5a0f5f90b6914c26f4b2213cc968b6a.jpg)

x̃₂(t)
(1)
2 0 2 2
2 2 2
... ... ...

周期冲激串信号

$$
T = 2
$$

解：周期冲激串 $\tilde{x}_{2}(t)=\cdots+\delta(t+2)+\delta(t)+\delta(t-2)+\cdots$

![](.memoria/images/8b7bddcdbbaac81e23a84c68a0185fc9ca628089ca82fa8e6c3e8bdf6c3bb970.jpg)

x₁(t)
*
δ(t 2)
=
y₁(t)
1
x(t) * δ(t-2) = x(t-2)
