FROM node:20-alpine as build
WORKDIR /app
COPY viewer/package.json /app/package.json
COPY viewer /app
RUN npm install && npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
