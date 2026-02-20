#  AI Image Upscaler

AI Image Upscaler is a FastAPI-powered application that enhances low-resolution images into high-quality, detailed, and realistic outputs using advanced AI super-resolution models such as Real-ESRGAN, SwinIR, and CodeFormer.

This project provides a clean user interface where users can upload an image, apply enhancement options, and download the upscaled result — all running locally.

---

##  Features

-  High-quality image upscaling (2x–4x and beyond depending on model)
-  Supports multiple AI models:
  - Real-ESRGAN → Best for general upscaling
  - SwinIR → Texture/detail-preserving enhancement
  - CodeFormer (optional)** → Face restoration mode
-  Optional noise reduction
-  Face enhancement mode for restoring old portraits
-  Works completely offline after installation
-  Simple web UI — no command line required for usage
-  Auto-saving of enhanced results

---

##  Tech Stack

| Area | Technology |
|------|------------|
| Backend | FastAPI (Python) |
| Frontend | HTML, CSS, JavaScript |
| AI Models | Real-ESRGAN, SwinIR, CodeFormer |
| Image Processing | PyTorch, OpenCV, Pillow |

---

##  Project Structure

AI-Upscaler
│
├── app.py                      # Main executable FastAPI server
├── requirements.txt            # Python dependencies
├── README.md
├── models_config.json          # Model configuration file
│
├── backend
│   ├── pipeline.py             # AI model processing logic
│   ├── process.py              # Abstraction layer used by FastAPI
│   └── utils.py                # Helper utilities (paths, IP detection, etc.)
│
├── static                      # Frontend assets (CSS, JS, images)
│
├── templates                   # HTML templates (UI layout)
│
├── outputs
│   └── images                  # Final processed/upscaled outputs
│
├── models                      # Model weight storage (optional based on setup)
│
├── weights                     # Additional pretrained model weights
│
├── Real-ESRGAN-master          # Real-ESRGAN model source
├── SwinIR                      # SwinIR model scripts
├── CodeFormer                  # CodeFormer face enhancement model
├── BSRGAN
├── EDVR
├── ECCV2022-RIFE
└── Restormer


---

##  How It Works

1. The user uploads an image through the web interface.
2. The file is processed and temporarily saved.
3. The backend pipeline launches the selected AI model and enhancement options.
4. The enhanced output is generated and stored in:


5. The final image is returned for download.

---

##  Installation Guide
  
###
1.Clone the Repository

```bash
git clone https://github.com/your-username/AI-Upscaler.git
cd AI-Upscaler

2️.Create a Virtual Environment

python -m venv venv

Activate environment:

Windows → venv\Scripts\activate
Mac/Linux → source venv/bin/activate

3️.Install Dependencies
pip install -r requirements.txt


Running the Application
Run:
python app.py
When the server starts, you’ll see something like:
============================================================
 AI Upscaler Started
 Local: http://127.0.0.1:7860
 LAN:   http://192.168.xx.xx:7860
============================================================
Open this link in your browser:
 http://127.0.0.1:7860


 Model Reference
Model	Best Use Case	Notes
Real-ESRGAN	General images	Default recommended
SwinIR	Photography, textures	Sharper results
CodeFormer	Faces/human subjects	Run after upscaling

Configuration file:
models_config.json

