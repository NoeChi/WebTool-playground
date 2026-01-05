# 網頁工具分享平台 - 前端 Dockerfile

# 建置階段
FROM node:20-alpine AS builder

WORKDIR /app

# 複製套件檔案
COPY package*.json ./

# 安裝依賴
RUN npm ci

# 複製原始碼
COPY . .

# 設定環境變數並建置
ARG VITE_API_BASE_URL=http://localhost:8000/api/v1
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL

RUN npm run build

# 執行階段
FROM nginx:alpine

# 複製建置成果
COPY --from=builder /app/dist /usr/share/nginx/html

# 複製 Nginx 設定
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
