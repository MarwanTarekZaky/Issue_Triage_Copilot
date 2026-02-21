
FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm i --quiet --no-audit --no-fund || true
COPY . .
EXPOSE 5178
CMD ["npm","run","dev","--","--host"]
