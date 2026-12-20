proxy_pass $backend_upstream;
proxy_http_version 1.1;
proxy_set_header Host $host;
proxy_set_header X-Real-IP $remote_addr;
proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
proxy_set_header Authorization $http_authorization;
proxy_set_header Connection "";
proxy_buffering off;          # needed for streaming replies
proxy_cache off;
proxy_read_timeout 300s;
proxy_next_upstream error timeout;
client_max_body_size 128k;
