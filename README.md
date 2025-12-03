# 个人博客项目 (Django)

这是一个基于 Python Django 框架的简单个人博客项目。

## 快速开始

### 1. 激活虚拟环境

在终端中运行：
```powershell
.\venv\Scripts\Activate.ps1
```

### 2. 创建超级用户 (用于登录后台发布文章)

运行以下命令并按照提示输入用户名、邮箱和密码：
```powershell
python manage.py createsuperuser
```

### 3. 启动开发服务器

```powershell
python manage.py runserver
```

### 4. 访问网站

*   **博客首页**: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
*   **管理后台**: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/) (使用刚才创建的超级用户登录)

## 项目结构

*   `my_blog/`: 项目配置目录
*   `blog/`: 博客应用目录
    *   `models.py`: 数据模型 (文章)
    *   `views.py`: 视图逻辑
    *   `templates/`: HTML 模板
*   `db.sqlite3`: 数据库文件
