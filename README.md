# 学堂在线与雨课堂习题核对

一个中文 Codex Skill，用来比对同一门课在学堂在线和雨课堂上的章节练习。它按题干查找唯一匹配，按选项文字换算字母，逐空核对平台公布的可接受写法。

默认只核对。用户明确要求且练习允许参考资料时，可由 Codex 在浏览器中预填整题空白的练习，提交由用户完成。配套的 Python 脚本只处理本地 JSON，不联网、不登录、不提交，也不读取浏览器数据。

## 安装

将本仓库克隆到本地，再把 [技能目录](skills/xuetangx-yuketang) 复制到 Codex 的技能目录。私有仓库需要已获授权的 GitHub 账号。以下命令适用于已登录 GitHub CLI 的 macOS 或 Linux 环境。

```sh
gh repo clone abinacruellaz-dot/xuetangx-yuketang
cd xuetangx-yuketang
dest="${CODEX_HOME:-$HOME/.codex}/skills/xuetangx-yuketang"
if [ -e "$dest" ]; then
  echo "目标已存在，保留现有版本。请先比较两个目录。"
else
  mkdir -p "$(dirname "$dest")" && cp -R skills/xuetangx-yuketang "$dest"
fi
```

如果下载了独立技能压缩包，解压后直接复制其中的 `xuetangx-yuketang` 文件夹。确保 `SKILL.md` 位于该文件夹的第一层。重新启动 Codex 后可在新会话中使用。

## 使用

> $xuetangx-yuketang 请核对我给出的学堂在线和雨课堂两个章节链接，列出选项重排、填空别名差异及需要人工确认的题目。只核对，不写入。

附上两个完整的章节链接，保留查询参数。网页核对需要当前会话能操作浏览器，并且两个平台都已登录。请在官网自行登录，勿把凭据、Cookie 或验证码交给脚本。若题干乱码，请依据实际渲染的页面核实。遇到缺图、公式不清或题干重复时留待复核。

## 本地试跑

在仓库根目录运行以下命令。只需 Python 3 标准库，无需课程账号。

```sh
python3 skills/xuetangx-yuketang/scripts/match.py < examples/practice.json
python3 -m unittest discover -s tests -v
```

[示例](examples/practice.json) 使用虚构的算术题。第 5 题的正确选项在来源页为 A、C，目标页的相同选项变为 B、A。第 6 题已经提交，第 7 题有两个空，第 8 题找不到唯一匹配。

| 输出标记 | 含义 | 处理方式 |
| --- | --- | --- |
| `candidate` | 匹配成功，目标状态为 `blank`，且目标未提供答案 | 预填前仍需核对题面、选项与填写权限 |
| `skip` | 已有答案、已作答或状态不明确 | 保留原内容 |
| `review` | 题干无唯一匹配、选项不一致、公布答案冲突等 | 查看 `reason` 并人工复核 |

输入按章节分开。填空题每个空用四个下划线标识，`published` 按空位顺序存放答案，同一空的多个别名用嵌套数组。输出的 `different_aliases` 标记两边写法集合不同、但仍有共同答案的空位，从 1 开始计数。详见 [SKILL.md](skills/xuetangx-yuketang/SKILL.md)。

仓库不附课程题库、个人作答记录或账号信息。自行核对的数据可存放在仓库根目录的 `local/` 中，该目录已加入 Git 忽略列表。
