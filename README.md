# 灌砂法压实度试验台

FastAPI 负责计算并生成带公式的 XLSX。Vue 3、Vite 和 Tailwind CSS 提供录入与 A4 打印。模板只提取了原文件的“打印”工作表，运行时不需要原始 XLS、Excel 或数据库。

## Docker 部署

镜像仓库为 [zhouc1230/yashidu](https://hub.docker.com/r/zhouc1230/yashidu)。以下示例使用 `latest` 标签，需先发布该标签。

```sh
docker pull zhouc1230/yashidu:latest
docker run -d --restart unless-stopped --name yashidu-cal -p 8000:8000 zhouc1230/yashidu:latest
```

打开 [试验台](http://localhost:8000)。服务没有登录限制，部署到公网前请配置访问控制和 HTTPS。

## 本地运行

使用 Python 3.11 和 Bun 1.4。已创建虚拟环境时可跳过第一步。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cd web
bun install --frozen-lockfile
bun --bun run build
cd ..
.venv/bin/python -m uvicorn app:app --port 8000
```

开发时可在另一个终端执行 `cd web && bun run dev`，Vite 将 /api 转发至本机 8000 端口。修改后端时可给 Uvicorn 加上 `--reload`。

## 填写和核对

- 初始值是模板示例。按实际测点数选择 1 至 6 个，替换现场和含水量测定数据。每个测点对应两个含水量盒。减少测点数时，隐藏列不参与统计，重新增加会恢复本次录入值。
- 在“工程信息”中设置工程、人员和试验参数。百分数按 93 表示 93% 输入。修改最大干密度会更新所有测点的取用值。
- 原表明确将剩余砂、圆锥及基板砂、湿料质量按 5 g 四舍五入。初始砂质量在样表均为 9000 g，按 10 g 取整是工具的假设。盒重等保留两位小数。两次含水量各保留一位小数，平均值按五成双保留一位小数。
- 压实度默认按干密度与取用最大干密度之比计算。手填后该点改用固定值，清空恢复公式。合格条件为压实度大于或等于标准。极值、标准差、代表值、变异系数沿用模板的斜线占位，未作评定。表内规程、标准文字沿用样例，请按实际项目核对。
- 打印时选 A4 纵向，建议关闭页眉页脚。网页打印使用黑白表格，Excel 也采用黑白样式。导出的取整输入为数值，后续在 Excel 中直接改动时需自行保持取整精度。

## 数据保留与清理

- **服务端**在内存中计算并生成 XLSX，不把填写内容或导出文件写入磁盘或数据库。响应结束后，相关对象可由运行时自动回收，无需设置定时清理任务。模板示例会随应用保留。
- **浏览器**只在当前页面内保存填写内容，不写入本地存储。页面一直打开时不会定时清空。重置或刷新会恢复模板示例，关闭前请先导出需要保留的数据。
- **下载文件**的临时链接在触发下载约 1 秒后自动失效。已保存到设备上的 XLSX 不会被应用自动删除，需要自行管理。

## 测试

```sh
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m unittest discover -s tests
```
