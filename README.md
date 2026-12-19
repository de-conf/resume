# 中文简历模板（XeLaTeX）

[查看我的简历](resume-zh.pdf) · [主文件](resume-zh.tex) · [构建流程](.github/workflows/ci.yml)

这是一个用 XeLaTeX 排版的中文简历，首页包含圆形头像和联系资料，其余按技能、教育、工作和项目经历分节。姓名、职位只写一次，页眉和 PDF 元数据会自动联动更新。

仓库内还预留了 MD5 自引用演示：最终生成的 `resume-zh.pdf` 末页会显示该文件自身的 MD5，与前面的碰撞开关块相配合。

## 先决条件

在 Ubuntu/Debian 上，按需安装：

```bash
sudo apt-get update
sudo apt-get install -y make zip latexmk texlive-xetex texlive-lang-chinese \
  texlive-latex-extra texlive-fonts-extra texlive-fonts-recommended texlive-plain-generic \
  ghostscript fontconfig fonts-noto-cjk
```

Python 依赖（仅个人版需要）：

```bash
python3 -m pip install --upgrade --target md5-hashquine/.cache pypdf==7.4.0 fonttools==4.69.1
```

## 生成自己的简历

在仓库根目录运行：

```bash
make zh
```

输出：

```
resume-zh.pdf
```

`make zh` 会先用 XeLaTeX 编译 `resume-zh.tex`，再运行 `md5-hashquine/build.py` 重写末页，并对生成的 PDF 做 MD5 自引用校验。校验失败时构建会终止。

快速校验命令：

```bash
python3 md5-hashquine/build.py --check resume-zh.pdf
gs -q -dSAFER -dBATCH -dNOPAUSE -dPDFSTOPONERROR -sDEVICE=nullpage resume-zh.pdf
```

生成的 PDF 是仓库发布的个人版，末页带有 MD5 演示行。同一份源码在不同字体环境下可能换行不同，因此 `resume-zh.pdf` 只能在同一套字体下稳定复现。

## 目录结构

```
resume/
├── Makefile                  # 构建规则：make zh / make template
├── .latexmkrc                # XeLaTeX 编译配置及 MD5 后处理
├── resume-zh.tex             # 简历主文件（唯一正文）
├── resume.cls                # 文档类：页边距、字体、主题色、资料区排版
├── page-style.tex            # 页眉页脚版式
├── resume.jpg                # 首页头像
├── fontawesome5.sty          # Font Awesome 5 本地映射
├── fontawesome5/             # 图标生成脚本与配置
│   └── make-fontawesome5.py
├── md5-hashquine/            # MD5 自引用构建相关
│   ├── optimized.pdf         # 预计算碰撞模板
│   ├── optimized.sha256      # 模板 SHA-256 校验值
│   ├── build.py              # 快速生成脚本（使用预计算模板）
│   ├── card.py               # 个人前缀安装脚本
│   ├── generate.py           # 碰撞文件从零构建脚本
│   └── LICENSE               # 碰撞图像数据许可（HE7086 MIT）
└── .github/workflows/ci.yml  # GitHub Actions 构建与发布流程
```

## 两个使用方向

### 方向一：构建自己的 MD5 碰撞文件

如果你需要从零开始生成个人版碰撞前缀，先确保已安装 HashClash v1.2b（Linux），并把 `md5_diffpathforward`、`md5_diffpathconnect` 等可执行文件放到 `md5-hashquine/.cache/hashclash/bin/`。

然后运行：

```bash
python3 md5-hashquine/generate.py
python3 -B md5-hashquine/card.py --install
```

`generate.py` 按顺序计算 512 组 UniColl 碰撞，并将进度写入进度文件；`card.py --install` 校验前缀，将结果安装为 `md5-hashquine/optimized.pdf`，并记录 SHA-256 到 `md5-hashquine/optimized.sha256`。

计算耗时较长，且断点不能在不同机器之间合并。完成后即可用 `make zh` 使用新模板生成个人简历。

### 方向二：使用预计算模板快速生成

仓库已保存个人构建的 `md5-hashquine/optimized.pdf`，无需安装 HashClash。直接运行即可：

```bash
make zh
python3 md5-hashquine/build.py --check resume-zh.pdf
md5sum resume-zh.pdf
```

构建时会校验模板的 SHA-256，不再请求上游发布页。

### 仅编译独立版模板

如果不需要 MD5 演示，只想快速预览排版：

```bash
make template
```

这会把 `resume-zh.tex`、`resume.cls`、`page-style.tex`、`resume.jpg` 复制到 `dist/template/` 并独立编译，输出 `dist/template/resume-zh.pdf`。解压后的四个文件可在任意带 XeLaTeX 的环境中重新编译：

```bash
latexmk -xelatex resume-zh.tex
```

## 配置与定制

### 姓名、职位与页眉页脚

编辑 `resume-zh.tex` 顶部，在 `\input{page-style}` 之后、`\begin{document}` 之前设置：

```tex
\name{明}{李}              % 中文模式下显示为“李明”
\tagline{Linux 系统工程师}
\keywords{Linux, Python, Ansible}
\profile{\email{li.ming@example.com}}
\renewcommand*{\footerLeft}{\resumeName\quad\today}
```

`\name` 先写名，再写姓；`\tagline` 用于页眉右侧和 PDF 标题；`\footerLeft` 用于页脚左侧。页眉页脚的版式（位置、字号、颜色、分隔线）在 `page-style.tex` 中定义。

### 照片

替换 `resume.jpg` 即可更新头像。如果不想显示照片，注释掉 `resume-zh.tex` 中的 `\photo{64pt}{resume.jpg}`。无论是否注释，`make template` 仍会打包 `resume.jpg`，删除它会导致构建缺少依赖。

### 黑白主题

文档类声明改为：

```tex
\documentclass[zh,monochrome]{resume}
```

## 发布行为

GitHub Actions 在推送到 `master` 时会编译并验证 PDF，仅当源码或构建依赖发生变化时，才会将通过检查的 `resume-zh.pdf` 回写到仓库。拉取请求不会回写文件。你无需手动提交生成的 PDF。

## 许可与致谢

- 简历内容：[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，作者 [de-conf](https://github.com/de-conf)。
- 简历文档类：[LPPL 1.3c](https://www.latex-project.org/lppl.txt)，基于 [YAAC](https://github.com/darwiin/yaac-another-awesome-cv)。
- Font Awesome 映射生成器：[MIT](fontawesome5/make-fontawesome5.py)，作者 Weitian LI。
- 碰撞图像数据：[HE7086 的 MIT 许可](md5-hashquine/LICENSE)。
