FROM python:3-slim-trixie

WORKDIR /app
COPY requirements.txt *.py /app/

RUN pip3 install -r requirements.txt; \
    rm -rf /root/.cache/

USER 1000
CMD [ "python3", "/app/mqtt.py" ]
