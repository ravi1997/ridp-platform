FROM node:18-alpine

# Set high-level security defaults
RUN apk add --no-cache curl
WORKDIR /usr/src/app

# Ensure we use the non-root 'node' user provided by the alpine-node image
COPY --chown=node:node package*.json ./
RUN npm install
COPY --chown=node:node . .

USER node
EXPOSE 3000
CMD [ "npm", "start" ]
