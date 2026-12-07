FROM python:3.12-slim
# Python del contenedor es independiente del Python instalado en Windows.
WORKDIR /app
COPY requirements.txt .
# Instala las dependencias antes de copiar el código para reutilizar esta capa.
RUN pip install --no-cache-dir -r requirements.txt
COPY reclamos ./reclamos
COPY app.py .
COPY .streamlit ./.streamlit
COPY examples/plantilla_reclamos.csv ./examples/plantilla_reclamos.csv
EXPOSE 8501
# Inicia la interfaz; Compose limita el acceso al equipo local.
CMD ["python", "-m", "streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
