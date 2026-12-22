# 🌳 东方木品家居 · 品牌独立站

一个从 0 到 1 独立完成的家居品牌电商独立站，对照「网站建设」岗位 JD 实现。

## ✨ 特性

- **整体架构**：Flask + SQLite，页面 / 数据 / 后台分层
- **前后端**：响应式页面、产品筛选、联系表单、后台内容管理
- **SEO 优化**：语义化 HTML、独立 meta、Open Graph、JSON-LD、sitemap.xml、robots.txt
- **性能兼容**：无外部依赖、图片懒加载、移动端适配
- **运营分析**：后台增删改产品、查看留言、访问统计看板

## 🚀 本地运行

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 启动服务
python app.py

# 3. 浏览器访问
# http://127.0.0.1:5000
```

## 🔐 后台管理

- 地址：`http://127.0.0.1:5000/admin/login`
- 演示账号：`admin` / `admin123`

> ⚠️ **安全提示**：演示账号与默认密钥仅用于本地开发。部署到公网前，请通过环境变量 `SECRET_KEY` 设置强密钥，并修改管理员密码。

## 📁 项目结构

```
dongfang-site/
├── app.py                  # Flask 主程序（路由 / 数据库 / 后台）
├── requirements.txt        # 依赖清单
├── site.db                 # SQLite 数据库（演示数据）
├── static/                 # 静态资源（CSS / JS / SVG 家具插画）
└── templates/              # Jinja2 模板
    ├── index.html          # 首页
    ├── products.html       # 产品列表
    ├── product.html        # 产品详情
    ├── about.html          # 品牌故事
    ├── contact.html        # 联系我们
    └── admin/              # 后台管理页面
```

## 🔗 在线演示

[orient-wood-home.app.workbuddy.host](https://orient-wood-home.app.workbuddy.host/?sharecode=PCL7UZO4T3)

---

Made with ❤️ by [罗文凯 / tukuai666](https://github.com/tukuai666)
