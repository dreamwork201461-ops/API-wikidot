from fastapi import FastAPI, HTTPException, Query
import requests
from bs4 import BeautifulSoup

app = FastAPI(title="免费 Wikidot 第三方 API")

@app.get("/")
def home():
    return {"status": "running", "message": "免费 Wikidot API 运行正常！"}

@app.get("/api/page")
def get_wikidot_page(
    site: str = Query(..., description="Wikidot 站点名称，例如 scp-wiki 或 mysite"),
    page: str = Query(..., description="页面全名，例如 scp-173 或 nav:side")
):
    # 拼接真正的 Wikidot 公开访问 URL
    url = f"https://{site}.wikidot.com/{page}"
    
    # 模拟浏览器 User-Agent，防止被锁
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    try:
        response = requests.get(url, headers=headers)
        
        if response.status_code == 404:
            raise HTTPException(status_code=404, detail="页面不存在")
        elif response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="无法连接到 Wikidot")
            
        # 开始解析网页内容
        soup = BeautifulSoup(response.text, "html.parser")
        
        # 1. 获取标题
        title_div = soup.find(id="page-title")
        title = title_div.text.strip() if title_div else "无标题"
        
        # 2. 获取正文核心 HTML 或文本内容
        content_div = soup.find(id="page-content")
        content_text = content_div.get_text() if content_div else ""
        
        # 返回标准的 JSON 数据
        return {
            "success": True,
            "site": site,
            "page": page,
            "url": url,
            "title": title,
            "content": content_text.strip()
        }

    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=500, detail=f"网络请求错误: {str(e)}")

# 本地调试运行代码
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="125.0.0.1", port=8000, reload=True)
