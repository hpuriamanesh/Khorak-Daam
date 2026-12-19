FROM node:22-slim AS build
WORKDIR /app
COPY package.json ./
COPY client/package.json client/package.json
COPY server/package.json server/package.json
RUN npm install
COPY client client
COPY server server
RUN npm run build

FROM node:22-slim
ENV NODE_ENV=production PORT=4000 DB_PATH=/data/khorak.db
WORKDIR /app
COPY package.json ./
COPY server/package.json server/package.json
COPY client/package.json client/package.json
RUN npm install --omit=dev --workspace server
COPY --from=build /app/server /app/server
COPY --from=build /app/client/dist /app/client/dist
RUN mkdir -p /data
EXPOSE 4000
CMD ["npm","start","--workspace","server"]
