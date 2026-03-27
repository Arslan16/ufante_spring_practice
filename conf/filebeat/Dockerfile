# conf/filebeat/Dockerfile
FROM docker.elastic.co/beats/filebeat:8.13.4

# Копируем конфиг внутрь образа (он будет принадлежать root)
COPY filebeat.yml /usr/share/filebeat/filebeat.yml

# Задаём рабочую директорию
WORKDIR /usr/share/filebeat

# Запуск filebeat в foreground
CMD ["filebeat", "-e", "-strict.perms=false"]
