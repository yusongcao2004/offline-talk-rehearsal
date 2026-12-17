# Offline talk rehearsal

[English](README.md) · 简体中文 · [Deutsch](README.de.md)

我用三张幻灯片和一份对应的 PDF 排练一段关于模型小车的 90 秒演讲。我在浏览器里打开 `slides.html`，把 `click-script.md` 留在我自己的屏幕上。我用按钮或方向键切换幻灯片。我的提示点是：HOLD 到 0:20，ROLL 到 0:55，PARK 到 1:20。如果幻灯片在 ROLL 卡住，我就打开 `backup.pdf` 的第 2 页接着讲。计划给切换留了十秒。

## 检查计划

我在仓库文件夹里运行下面的命令。检查器需要 Python 3.9 或更高版本，以及 PATH 上有 Poppler 的 `pdftotext`。它不用额外的 Python 包。

```sh
python3 check_talk.py
```

用附带的文件，我得到三张幻灯片、计划 80 秒、富余 10 秒。修改演讲时，我用 `data-slide` 从 1 开始给 `section` 元素编号，并给每张幻灯片一个非空的 `h2` 标题。我把同样的标题作为可选中的文字，单独一行放在对应的 PDF 页面上。检查器会数页数，并在每一页上查找标题行。图画部分我用眼睛检查。

在 `timing.tsv` 里，我保留表头，并按顺序每张幻灯片写一行用制表符分隔的记录。第二列是一个正整数秒数。我可以用 `--budget` 加一个正整数秒数来设定不同的上限。

在下面的例子里，我故意给第 2 张幻灯片多加了 15 秒。我期望退出状态为 1，并看到消息 `FAIL: planned 95s exceeds budget 90s by 5s`。

```sh
python3 check_talk.py --timing examples/over-budget.tsv
```

## 排练切换

我用 `rehearsal.md` 记录观众在双屏时和单窗口共享时分别看到什么。我在演讲计时继续走的情况下，给切换到 PDF 的过程计时。最后一个练习里，我单独打开 PDF，只用它的三页讲完整个演讲。

## 运行测试

```sh
tests/run.sh
```

我用 POSIX shell 和同样的检查工具运行离线测试。我可以设置 `PYTHON` 来选择解释器。如果 PATH 上有 Node.js 16 或更高版本，测试套件还会模拟按钮点击和方向键。它不用任何 Node 包。
