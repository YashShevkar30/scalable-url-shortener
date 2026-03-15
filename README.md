# Scalable URL Shortener API

[![CI](https://github.com/YashShevkar30/scalable-url-shortener/actions/workflows/ci.yml/badge.svg)](https://github.com/YashShevkar30/scalable-url-shortener/actions)

A massive-scale URL shortener capable of extremely high throughput read/redirect operations. Highly applicable for system design interview showcases.

## 🏗️ Architecture Design (High-Level)
1. **Id Generation:** Avoiding complicated distributed GUID mapping, instances utilize the integer Auto-Increment PK inside a relational PostgreSQL database.
2. **Slug Generation:** Mathematical `Base62` conversion of the PK transforms a billion URLs into 6-character, globally unique, vanity-free string slugs in memory. 
3. **Read Path Optimization:** Utilizing the **Read-Through Cache** pattern; every `GET /slug` queries an extreme-throughput `Redis` instance in `O(1)` memory. 
4. **Resiliency:** When cold Cache-Misses occur, the system safely falls back to PostgreSQL indexed binary-tree searches ensuring 100% uptime.

## 🚀 Usage (Docker)
```bash
docker-compose up -d
curl -X POST http://localhost:8000/shorten -H "Content-Type: application/json" -d '{"target_url": "https://yash.io/resume"}'
```

## 📄 License
MIT License - Yash Shevkar
