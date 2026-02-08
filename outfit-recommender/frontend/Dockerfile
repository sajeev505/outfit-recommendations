# =============================================================================
# OUTFIT RECOMMENDER - FRONTEND DOCKERFILE
# =============================================================================
# Multi-stage build for optimized production image
# Build: Node.js 18 Alpine
# Serve: Nginx Alpine
# Final size: ~25MB
# =============================================================================

# -----------------------------------------------------------------------------
# STAGE 1: Dependencies - Install node modules
# -----------------------------------------------------------------------------
FROM node:18-alpine as deps

WORKDIR /app

# Copy package files
COPY package.json package-lock.json* ./

# Install dependencies
RUN npm ci --only=production=false

# -----------------------------------------------------------------------------
# STAGE 2: Builder - Build the application
# -----------------------------------------------------------------------------
FROM node:18-alpine as builder

WORKDIR /app

# Copy dependencies from deps stage
COPY --from=deps /app/node_modules ./node_modules

# Copy source code
COPY . .

# Build arguments for environment variables
ARG VITE_API_URL=http://localhost:8000
ARG VITE_APP_NAME="Outfit Recommender"

# Set environment variables for build
ENV VITE_API_URL=${VITE_API_URL} \
    VITE_APP_NAME=${VITE_APP_NAME}

# Build the application
RUN npm run build

# -----------------------------------------------------------------------------
# STAGE 3: Production - Serve with Nginx
# -----------------------------------------------------------------------------
FROM nginx:alpine as production

# Labels
LABEL maintainer="Culture Circle <dev@culturecircle.com>" \
    version="1.0.0" \
    description="Outfit Recommender Frontend"

# Remove default nginx static assets
RUN rm -rf /usr/share/nginx/html/*

# Copy built assets from builder
COPY --from=builder /app/dist /usr/share/nginx/html

# Copy nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Add non-root user
RUN addgroup -g 1000 -S appgroup && \
    adduser -u 1000 -S appuser -G appgroup && \
    chown -R appuser:appgroup /usr/share/nginx/html && \
    chown -R appuser:appgroup /var/cache/nginx && \
    chown -R appuser:appgroup /var/log/nginx && \
    touch /var/run/nginx.pid && \
    chown -R appuser:appgroup /var/run/nginx.pid

# Expose port 80
EXPOSE 80

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD wget --no-verbose --tries=1 --spider http://localhost:80/ || exit 1

# Start nginx
CMD ["nginx", "-g", "daemon off;"]

# -----------------------------------------------------------------------------
# STAGE 4: Development - With hot reload
# -----------------------------------------------------------------------------
FROM node:18-alpine as development

WORKDIR /app

# Copy package files
COPY package.json package-lock.json* ./

# Install all dependencies including devDependencies
RUN npm ci

# Copy source code
COPY . .

# Expose Vite dev server port
EXPOSE 5173

# Development command
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
