FROM node:22-alpine
WORKDIR /app
COPY --chown=node:node server.js ./
ARG APP_VERSION=1.0
ENV APP_VERSION=${APP_VERSION}
ENV PORT=80
EXPOSE 80
USER node
CMD ["node","server.js"]
