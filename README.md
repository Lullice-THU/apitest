# API Tester - API批量测试工具

![Python](https://img.shields.io/badge/python-3.8+-blue)
![License](https://img.shields.io/badge/license-MIT-green)
[![Stars](https://img.shields.io/github/stars/Lullice-THU/apitest?style=social)](https://github.com/Lullice-THU/apitest/stargazers)

高效的API测试和监控工具。

## ⭐ 如果对你有帮助

请给我们点个 Star ⭐

## 功能

- 📡 批量API请求
- ⏱️ 性能测试
- 📊 响应断言
- 🔄 定时任务
- 📈 报告生成

## 安装

```bash
pip install -r requirements.txt
```

## 使用

### 基础测试
```bash
python api_tester.py --url https://api.example.com/health
```

### 批量测试
```bash
python api_tester.py --config endpoints.yaml
```

### 性能测试
```bash
python api_tester.py --url https://api.example.com --perf-test --requests 100
```

## 配置文件示例

```yaml
endpoints:
  - name: "健康检查"
    url: "https://api.example.com/health"
    method: "GET"
    expected_status: 200
    
  - name: "用户列表"
    url: "https://api.example.com/users"
    method: "GET"
    expected_status: 200
    timeout: 10
```

## License

MIT
