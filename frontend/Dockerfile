# Use Node.js 20 LTS Alpine for smaller image size
# Vite 7.2.4 requires Node.js 20.19+ or 22.12+
# Using node:20-alpine ensures we get the latest 20.x version (20.19.6+)
FROM node:20-alpine

# Set working directory
WORKDIR /app

# Set environment variables
ENV NODE_ENV=development

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci

# Copy project files
COPY . .

# Expose port
EXPOSE 3000

# Default command (can be overridden in docker-compose.yml)
CMD ["sh", "-c", "npm run dev -- --host 0.0.0.0 --port 3000"]
