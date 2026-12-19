FROM node:22-bookworm
WORKDIR /app
COPY package*.json ./
ENV npm_config_nodedir=/usr/local
RUN npm ci --omit=dev
COPY src ./src
CMD ["node","src/app.js"]
