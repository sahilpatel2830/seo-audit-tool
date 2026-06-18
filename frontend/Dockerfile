#serve static files
FROM nginx:alpine

# Remove default nginx page
RUN rm -rf /usr/share/nginx/html/*

# Copy our frontend files
COPY . /usr/share/nginx/html

# Expose port
EXPOSE 80




