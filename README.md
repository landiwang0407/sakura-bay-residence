# 樱屿 · 海岸私邸

**Sakura Bay Residence ・ R01**　 一半是海，一半是我们。

![主卧的 Blender Cycles 渲染](docs/gallery/cycles-03.jpg)

## 本机预览

需要 Node.js 22.12 或更高版本和支持 WebGL 2 的浏览器。在包含 package.json 的目录打开终端，首次运行依次执行以下命令。

```sh
npm ci
npm run dev -- --host 127.0.0.1
```

下次只执行第二条。打开 [本机漫游](http://127.0.0.1:5197/sakura-bay-residence/)。Windows PowerShell 若拦截脚本，使用 npm.cmd。项目已带网页模型，日常运行无需安装 Blender。用 Ctrl+C 结束预览。

电脑用 WASD 行走，拖动或方向键转头。Shift 加速，E 进行就近操作，H 隐藏界面，G 打开选景，M 开关海浪声，N 切换昼夜。手机和平板用左下摇杆走路，另一根手指滑动环顾。点底部地名切换位置。

`npm test` 做模型和行走检查，`npm run build` 执行 TypeScript 检查和生产构建。用 `npm run preview -- --host 127.0.0.1` 后打开 [生产预览](http://127.0.0.1:4197/sakura-bay-residence/)。
