# 读取方法

## 定位辅助脚本

将 `<skill-base-dir>` 换成已安装的技能目录或技能库根目录。

```bash
READ_SCRIPT_DIR=""
for candidate in \
  "<skill-base-dir>/scripts" \
  "<skill-base-dir>/skills/fenix-read/scripts"; do
  if [ -f "$candidate/fetch.sh" ]; then
    READ_SCRIPT_DIR="$candidate"
    break
  fi
done
if [ -z "$READ_SCRIPT_DIR" ]; then
  echo "找不到读取脚本，请核对技能安装目录" >&2
  exit 1
fi
```

## 本地提取

直接访问来源站点，在本地提取正文。失败时查看结构化诊断。

```bash
bash "$READ_SCRIPT_DIR/fetch.sh" "{url}"
```

只有用户已同意并且链接公开时，才启用第三方提取。

```bash
bash "$READ_SCRIPT_DIR/fetch.sh" --use-proxy "{url}"
```

认证、内部或敏感链接只走已授权的来源通道。插件已安装不能代替用户同意。JSON 结果先提取正文，按请求交付。

## DeepSeek 搜索与读取

通过当前任务已授权的环境提供 `DEEPSEEK_API_KEY`。没有凭据时脚本退出 2，不发送请求。

```bash
python3 "$READ_SCRIPT_DIR/deepseek.py" search "{query}" --count 10
python3 "$READ_SCRIPT_DIR/deepseek.py" fetch "{url}"
```

查询长度为 1 至 128 字符。`--content` 请求页面内容，`--json` 保留原始结果。评级、相关性和摘要供筛选，引用事实前核对正文。费用以服务方现行规则为准，客户端超时、失败或空结果不能证明服务端未处理或未计费。

## 读取 GitHub 文件

文件优先用仓库连接器、原始内容或已授权的 `gh`。非默认分支或指定提交需传入其 ref。

```bash
# 公开仓库的指定文件
curl -fsSL "https://raw.githubusercontent.com/{user}/{repo}/{ref}/{path}"

# 用已授权的 gh 读取指定版本
gh api -X GET "repos/{user}/{repo}/contents/{path}" -f ref="{ref}" --jq '.content' | base64 -d
```

## 远程 PDF

下载到会话临时目录，用已有 PDF 提取能力。仅当用户已同意时，才将公开链接交给第三方读取服务。

```bash
READ_PDF_DIR=$(mktemp -d)
curl -fL "{pdf_url}" -o "$READ_PDF_DIR/input.pdf"
pdftotext -layout "$READ_PDF_DIR/input.pdf" -
```

## 本地 PDF

按可用工具选用 Marker、Poppler 或 pypdf。关注层次、表格和页码时，核对真实输出。

```bash
# 保留布局时可用 Marker
marker_single /path/to/file.pdf --output_dir "${READ_OUTPUT_DIR:-/tmp/read-output}"

# 纯文本优先用 Poppler
pdftotext -layout /path/to/file.pdf - | sed 's/\f/\n---\n/g'

# 已安装 pypdf 时的回退
python3 -c "
import pypdf, sys
r = pypdf.PdfReader(sys.argv[1])
print('\n\n'.join(p.extract_text() for p in r.pages))
" /path/to/file.pdf
```

## 飞书文档

API 脚本需要 `requests`、已授权的应用凭据 `FEISHU_APP_ID`、`FEISHU_APP_SECRET`，以及 `docx:document:readonly` 和 `wiki:wiki:readonly`。它支持 docx 与 wiki，旧版 `/docs/` 需要有权限的转换或公开页面。

```bash
python3 "$READ_SCRIPT_DIR/fetch_feishu.py" "{url}"
```

当用户选择 OAuth，或应用凭据不可用且已有 CLI 登录时，可使用下面的入口。安装和登录按任务授权执行。对返回的文档 JSON 提取正文后再交付。

```bash
lark-cli docs +fetch --doc "{url}" --format json
```

## 微信公众号

先用[本地提取](#本地提取)，失败后用本地浏览器脚本。脚本依赖 Playwright、Beautiful Soup、lxml 和 Chromium，已有授权时补齐依赖。

```bash
python3 "$READ_SCRIPT_DIR/fetch_weixin.py" "{url}"
```
