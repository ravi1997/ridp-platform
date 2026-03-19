# --- Stage 1: Build Flutter Web ---
FROM ghcr.io/cirruslabs/flutter:3.27.0 AS build-env

WORKDIR /app
COPY . .
RUN flutter pub get
RUN flutter build web --release

# --- Stage 2: Serve with Nginx ---
FROM nginx:alpine
COPY --from=build-env /app/build/web /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
