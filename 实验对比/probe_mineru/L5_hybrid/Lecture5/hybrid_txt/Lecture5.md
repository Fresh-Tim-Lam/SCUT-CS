## 计算机图形学与虚拟现实

第五讲：光栅化、采样与抗锯齿

冼楚华

华南理工大学计算机科学与工程学院 | 2026 年秋季学期

![](images/8a4580ec0e438c15274f6edc58d1b8878779ad19f91ca11dcca9b51289b1bd65.jpg)

<details>
<summary>scatter</summary>

| X | Y |
| --- | --- |
| ~1 | ~1 |
| ~2 | ~2 |
| ~3 | ~3 |
| ~4 | ~4 |
| ~5 | ~5 |
</details>

## 上节课回顾

## 观测变换观测

视图 / 相机变换  
投影变换

正交投影  
透视投影

## 本 讲内 容

完成观测变换

视口变换

光栅化

不同的光栅显示器  
三角形光栅化

遮挡与可见性

## 透 视 投 影

近裁剪面的 l, r, b, t 是什么？

若已直接给出这些参数，就没有问  
题。  
有时人们更愿意使用：

垂直视场角（fovY）和

宽高比

（假设对称，即 l = r,b = t）

![](images/20e91539c8d614a4f7c175aa7a0f4f731b961b5820b6a1ba73efb99ee3d05ad0.jpg)

<details>
<summary>natural_image</summary>

Pure geometric diagram of interconnected nodes and lines without any text, numbers, or symbols
</details>

![](images/931a481c2b15faef35c7516027d6b44ac5d729ba9e8021fe42ec713a715896c9.jpg)

<details>
<summary>natural_image</summary>

Pure geometric diagram of a cube with internal lines and nodes, no text or symbols present
</details>

![](images/df5f0f68fa95de6b0267e76e2f1f972cbb40ad4a798d7af0d7f5bd876fb9ba80.jpg)

<details>
<summary>text_image</summary>

垂直
视场角
(FOVY)
宽度
高度
</details>

宽高比 = 宽度 / 高度

## 透 视 投 影

如何由 fovY 和宽高比得到 l, r, b, t？

很简单

![](images/7aed62f26a131d98b09bc30fb30f3acdf401e43f1bcf83538ac2a4533d04acd7.jpg)

<details>
<summary>text_image</summary>

Y
(0, t, n)
fovY / 2
Z
|n|
</details>

$$
\tan {\frac {f o v Y}{2}} = \frac {t}{| n |}
$$

$$
a s p e c t = \frac {r}{t}
$$

## MVP 之后还需要什么

模型变换（放置物体）  
视图变换（放置相机）  
投影变换

正交投影（长方体到“规范”立方体 [ 1,1]<sup>3</sup>）  
透视投影（视锥体到“规范”立方体）

规范立方体接下来到哪里？