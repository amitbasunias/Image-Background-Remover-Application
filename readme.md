# AI Background Remover — Multi-Engine Image Segmentation

A Python Flask application for removing image backgrounds using multiple AI-powered segmentation models. Choose between different inference engines to process images, generate transparent PNGs, and compare background removal approaches through a simple web interface.

Built with **Python, Flask, PyTorch, Transformers, rembg, and Pillow**.

[Application Preview](docs/app.png)

[Result Preview](docs/result.png)

## ✨ Features

- **Multiple AI Engines:** Choose from five background removal options powered by different segmentation models.
- **Transparent PNG Output:** Automatically generates PNG images with transparent backgrounds.
- **Model Caching:** Loads models into memory and reuses them across requests to reduce repeated initialization overhead.
- **Web Interface:** Upload images and select your preferred processing engine through a Flask-powered frontend.
- **REST API:** Process images programmatically using the `/remove-bg` endpoint.
- **Processing Metrics:** Returns image processing time for each successful request.
- **Unique File Naming:** Generates unique identifiers for uploaded and processed images.
- **Configurable Upload Limit:** Supports uploads up to 16 MB by default.

## 🧠 Supported AI Engines

The application currently supports five engine configurations:

| Engine | Underlying Model / Library | Description |
|---|---|---|
| `rembg_u2net` | U²-Net | General-purpose background removal |
| `rembg_birefnet` | BiRefNet General | General-purpose foreground segmentation |
| `rembg_portrait` | BiRefNet Portrait | Portrait-oriented background removal |
| `tbg_base` | Transparent Background | Base processing mode |
| `tbg_fast` | Transparent Background | Fast processing mode |
| `rmbg2` | BRIA RMBG 2.0 | Transformer-based background removal |

**Note:** These are six engine configurations, including two Transparent Background modes.

Each engine has different performance, memory, and segmentation characteristics. Actual processing speed and output quality depend on the hardware, image dimensions, and selected model.

## 🏗️ Architecture

The application follows a modular processing architecture:

1. **Frontend:** Accepts image uploads and engine selection.
2. **Flask API:** Validates incoming requests and manages file handling.
3. **Model Manager:** Loads and caches AI models in memory.
4. **Processing Router:** Routes images to the selected segmentation engine.
5. **Image Processing:** Converts the resulting segmentation mask into a transparent PNG.
6. **Output Handler:** Returns the original image URL, processed image URL, and processing metadata.

### Processing Flow

```text
                 ┌──────────────────┐
                 │   Web Frontend   │
                 │  Image Upload    │
                 └────────┬─────────┘
                          │
                          ▼
                 ┌──────────────────┐
                 │    Flask API     │
                 │  /remove-bg      │
                 └────────┬─────────┘
                          │
                          ▼
                 ┌──────────────────┐
                 │ Processing Router│
                 │ Engine Selection │
                 └────────┬─────────┘
                          │
           ┌──────────────┼──────────────┐
           │              │              │
           ▼              ▼              ▼
       ┌────────┐    ┌──────────┐   ┌──────────┐
       │ rembg  │    │    TBG   │   │  RMBG 2  │
       │ Models │    │  Models  │   │  Model   │
       └────┬───┘    └────┬─────┘   └────┬─────┘
            │             │              │
            └─────────────┼──────────────┘
                          │
                          ▼
                 ┌──────────────────┐
                 │ Transparent PNG  │
                 │ Output Generator │
                 └────────┬─────────┘
                          │
                          ▼
                 ┌──────────────────┐
                 │   JSON Response  │
                 │ Original + Result│
                 └──────────────────┘
```

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Flask | Web framework and REST API |
| PyTorch | Deep learning inference |
| Transformers | RMBG 2.0 model integration |
| rembg | U²-Net and BiRefNet integration |
| Transparent Background | Additional segmentation engine |
| Pillow | Image loading, conversion, and processing |
| UUID | Unique upload and output filenames |

## 📁 Project Structure

```text
background-remover/
│
├── app.py
│
├── templates/
│   └── index.html
│
├── static/
│   ├── uploads/
│   │
│   └── outputs/
│
├── requirements.txt
├── README.md
└── .gitignore
```

The `uploads/` and `outputs/` directories are automatically created when the application starts.

## 🚀 Getting Started

### 1. Prerequisites

- Python 3.10 or newer
- pip
- Git
- Sufficient RAM and disk space for the selected AI models

CPU inference is configured for the Transparent Background engine. The other engines may also run on CPU depending on their installed dependencies and configurations.

### 2. Clone the Repository

```bash
git clone https://github.com/amitbasunias/Image-Background-Remover-Application.git

cd background-remover
```

### 3. Create a Virtual Environment

Linux / macOS:

```bash
python3 -m venv venv

source venv/bin/activate
```

Windows:

```powershell
python -m venv venv

venv\Scripts\activate
```

### 4. Install Dependencies

Install the dependencies required by the engines you intend to use.

```bash
pip install flask pillow rembg transparent-background
```

For the RMBG 2.0 engine:

```bash
pip install torch torchvision transformers
```

**Important:** PyTorch installation can vary depending on your operating system, Python version, and CPU/GPU configuration. Refer to the official [PyTorch installation guide](https://pytorch.org/get-started/locally/) for the appropriate installation command.

For reproducible installations, use a project-specific `requirements.txt` with compatible, tested package versions.

### 5. Run the Application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

The Flask development server runs on port `5000`.

## 🔌 API Documentation

### Remove Image Background

**Endpoint:**

```http
POST /remove-bg
```

**Content-Type:**

```text
multipart/form-data
```

#### Request Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `image` | File | Yes | Image to process |
| `engine` | String | No | Background removal engine; defaults to `rembg_birefnet` |

#### Available Engine Values

```text
rembg_u2net
rembg_birefnet
rembg_portrait
tbg_base
tbg_fast
rmbg2
```

#### Example Request

Using cURL:

```bash
curl -X POST http://127.0.0.1:5000/remove-bg \
  -F "image=@photo.jpg" \
  -F "engine=rembg_birefnet"
```

#### Successful Response

HTTP `200 OK`

```json
{
  "original_url": "/static/uploads/abc123_orig.jpg",
  "result_url": "/static/outputs/abc123_rembg_birefnet.png",
  "download_filename": "nobg_photo.png",
  "elapsed_seconds": 3.42,
  "engine": "rembg_birefnet"
}
```

*Example response structure; filenames and processing time will vary.*

#### Error Responses

| Status Code | Description |
|---|---|
| 400 | Missing image or empty filename |
| 500 | Missing dependency or image processing failure |
| 413 | Uploaded file exceeds the configured 16 MB limit |

## ⚙️ Model Caching

Loading deep learning models repeatedly can introduce unnecessary initialization overhead.

This application uses an in-memory model cache:

```python
MODEL_CACHE = {}
```

Each engine initializes its model only when first requested.

Subsequent requests reuse the cached model instance instead of loading it again.

Benefits:

- Reduced model initialization overhead.
- Faster subsequent requests.
- Better reuse of memory-loaded model instances.

The cache is process-local. Running multiple Flask worker processes will create separate model instances in each process.

## 🖥️ Hardware Considerations

Model inference can be resource-intensive.

| Resource | Consideration |
|---|---|
| CPU | Supports CPU-based processing |
| RAM | Depends on the selected model and image dimensions |
| GPU | Can improve inference performance when properly configured |
| Storage | Required for model weights, dependencies, uploads, and outputs |

The RMBG 2.0 implementation currently loads its model without explicitly specifying a GPU device. GPU acceleration is therefore not automatically configured for that engine.

## 🔒 Security and Deployment Notes

This project is intended as a development and demonstration application.

Before deploying it publicly, consider implementing:

- Production WSGI server such as Gunicorn.
- File type and image content validation.
- Image dimension and decompression-bomb protection.
- Authentication and rate limiting where appropriate.
- Automatic cleanup of uploaded and processed images.
- Secure upload and output storage.
- Request concurrency and model inference management.
- Debug mode disabled in production.
- HTTPS through a reverse proxy such as NGINX.

**Never expose Flask's debug server directly to the public internet.**

## 🛣️ Roadmap

Potential improvements for future versions:

- [ ] Drag-and-drop image upload.
- [ ] Before-and-after image comparison slider.
- [ ] Batch image processing.
- [ ] Background processing with task queues.
- [ ] Automatic cleanup of temporary files.
- [ ] Configurable image output formats.
- [ ] Image size and dimension validation.
- [ ] GPU acceleration and device selection.
- [ ] Processing history and download management.
- [ ] Docker-based deployment.
- [ ] Production deployment with Gunicorn and NGINX.

## 🤝 Contributing

Contributions, suggestions, and bug reports are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Commit your changes.
4. Open a pull request.

## 📄 License

Choose and add an appropriate open-source license before distributing this project.

**Important:** The BRIA RMBG 2.0 model has its own licensing terms. The licenses and usage restrictions of the underlying models and libraries apply independently of this repository's license. Review each dependency's terms before commercial deployment.

## 👨‍💻 Author

**Your Name**

- GitHub: [@amitbasunias](https://github.com/amitbasunis)


---

If you find this project useful, consider giving the repository a ⭐ on GitHub.

**Built with Python and open-source AI image segmentation technologies.**