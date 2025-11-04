# AI Basketball Analysis

<p align="center">
    <img src="./static/img/analysis.gif" width="960" height="300">
</p>

<p align="center">
    <a target="_blank" href="https://travis-ci.com/chonyy/AI-basketball-analysis" title="Build Status"><img src="https://travis-ci.com/chonyy/AI-basketball-analysis.svg?branch=master"></a>
    <a target="_blank" href="#" title="language count"><img src="https://img.shields.io/github/languages/count/chonyy/AI-basketball-analysis"></a>
    <a target="_blank" href="#" title="top language"><img src="https://img.shields.io/github/languages/top/chonyy/AI-basketball-analysis?color=orange"></a>
    <a target="_blank" href="https://img.shields.io/github/pipenv/locked/python-version/chonyy/daily-nba" title="Python version"><img src="https://img.shields.io/github/pipenv/locked/python-version/chonyy/daily-nba?color=green"></a>
    <a target="_blank" href="https://opensource.org/licenses/MIT" title="License: MIT"><img src="https://img.shields.io/badge/License-MIT-blue.svg"></a>
    <a target="_blank" href="#" title="repo size"><img src="https://img.shields.io/github/repo-size/chonyy/AI-basketball-analysis"></a>
    <a target="_blank" href="http://makeapullrequest.com" title="PRs Welcome"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg"></a>
</p>

> 🏀 **Analyze basketball shots and shooting pose with machine learning!**

_This is an AI-powered application focused on **object detection** to analyze basketball shots. The app allows users to upload basketball videos for analysis or submit **POST requests** to an API. Results include detailed shot and pose analysis based on object detection data. The project utilizes **OpenPose** to compute body keypoints and other metrics._

---

## 📖 _Project Overview_

_AI Basketball Analysis leverages artificial intelligence to break down basketball shots by detecting player movements, shot accuracy, and pose data. It uses the popular [OpenPose](https://github.com/CMU-Perceptual-Computing-Lab/openpose) framework for human pose estimation. Whether you're a developer or sports analyst, this project helps explore how AI can automate and enhance basketball analysis._

> **Important**: _This project is for **noncommercial research use only**, as it uses OpenPose's license. Please review the [LICENSE](https://github.com/chonyy/AI-basketball-analysis/blob/master/LICENSE) for details._

_If you're new to human pose estimation, check out this [summary article](https://towardsdatascience.com/openpose-research-paper-summary-realtime-multi-person-2d-pose-estimation-3563a4d7e66) that breaks down OpenPose's key concepts._

---

## 🚀 _Getting Started_

### _Quick Install (Recommended)_

_For a fully automated setup, use the installation script:_
```bash
git clone https://github.com/chonyy/AI-basketball-analysis.git
cd AI-basketball-analysis
./install.sh
```

_The script will automatically:_
- _Create a Python 3.9 virtual environment_
- _Install all dependencies_
- _Create the `.env` configuration file_
- _Set up necessary directories_

### _Manual Installation_

_If you prefer to install manually, follow these steps:_

### 1. **Clone the Repository**
_To get a copy of the project, run the following command:_
```bash
git clone https://github.com/chonyy/AI-basketball-analysis.git
cd AI-basketball-analysis
```

### 2. **Set Up Python Environment (Recommended)**
_Create a virtual environment to keep dependencies isolated:_
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate
```

### 3. **Configure Environment Variables**
_Copy the example environment file and customize it:_
```bash
cp env.example .env
```

_Edit the `.env` file with your preferred settings:_
```env
# Security - IMPORTANT: Change this in production!
SECRET_KEY=your-unique-secret-key-here

# Application Settings
UPLOAD_FOLDER=./static/uploads
MAX_CONTENT_LENGTH=16777216

# Server Configuration
HOST=0.0.0.0
PORT=5000
FLASK_DEBUG=True
```

> **⚠️ Security Note**: _Never commit your `.env` file to version control. The `.gitignore` file is already configured to exclude it._

### 4. **Install Dependencies**
_With your virtual environment activated, install all required packages:_
```bash
pip install -r requirements.txt
```

> **⚠️ Important Notes**:
> - _**Python 3.9 recommended** (TensorFlow 2.17.1 compatibility)_
> - _**OpenPose functionality limited on macOS**: The included OpenPose binaries are compiled for Linux. On macOS, shot detection and trajectory analysis work, but pose angle analysis (elbow, knee) is not available._
> - _**GPU with CUDA support** recommended for OpenPose on Linux systems_
> - _See **LIMITACIONES.md** for detailed information about platform-specific limitations_

### 5. **Run the Application**
_Once everything is set up, launch the application:_
```bash
python app.py
```

_Or if you're in a production environment, use Gunicorn:_
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

_The application will be available at `http://localhost:5000` where you can upload basketball videos or images for analysis._

### 6. **Deactivate Virtual Environment**
_When you're done working on the project:_
```bash
deactivate
```

### 7. **Verify Installation**
_Test that everything is working:_
```bash
# Check Flask is accessible
python -c "import flask; print('Flask:', flask.__version__)"

# Verify TensorFlow installation
python -c "import tensorflow as tf; print('TensorFlow:', tf.__version__)"
```

### _Hosting Options_
_If you'd prefer not to run the project locally, you can try these alternatives:_

#### **Google Colab** _(No GPU required!)_
_Thanks to [hardik0](https://github.com/hardik0/AI-basketball-analysis-on-google-colab), you can experiment with the AI Basketball Analysis in **Google Colab** without needing your own GPU:_
[![Google Colab Badge](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hardik0/AI-basketball-analysis-on-google-colab/blob/master/AI_basketball_analysis_google_colab.ipynb)

#### **Heroku Hosting**
_This project is also available on [Heroku](https://ai-basketball-analysis.herokuapp.com/), though note that heavy computations like TensorFlow may cause timeout errors on Heroku due to limited resources. For best performance, it's recommended to run the app locally._

---

## ⚠️ _Platform Limitations_

### **macOS Users**
OpenPose is not natively compatible with macOS. The system will work with **limited functionality**:
- ✅ **Works**: Basketball detection, shot counting, trajectory analysis
- ❌ **Limited**: Pose angle analysis (elbow, knee angles will show as 0°)

For full functionality, use:
- **Linux** with NVIDIA GPU and CUDA support
- **Google Colab** (see link above)
- **Docker** with GPU support

See **LIMITACIONES.md** for detailed information and solutions.

---

## 📋 _Best Practices_

### **Environment Variables**
- _Always use `.env` file for sensitive configuration_
- _Never commit `.env` to version control_
- _Use `env.example` as a template for other developers_
- _Change `SECRET_KEY` in production environments_

### **Virtual Environment**
- _Keep dependencies isolated from system Python_
- _Activate virtual environment before installing packages_
- _Document Python version requirements_

### **Security**
- _Generate a strong `SECRET_KEY` for production: `python -c "import secrets; print(secrets.token_hex(32))"`_
- _Set `FLASK_DEBUG=False` in production_
- _Limit `MAX_CONTENT_LENGTH` to prevent large file uploads_
- _Use HTTPS in production deployments_

### **Development Workflow**
```bash
# 1. Activate environment
source venv/bin/activate

# 2. Make your changes
# ... code ...

# 3. Test locally
python app.py

# 4. Deactivate when done
deactivate
```

---

## 🛠️ _Project Structure_

_Here’s a breakdown of the key components of the project:_
<p align="center">
    <img src="./static/img/structure.png">
</p>

- **app.py**: _Main file to run the web application._
- **/static**: _Contains all static assets like images, CSS, and JavaScript._
- **/models**: _Directory containing pre-trained models for object detection._
- **/scripts**: _Utility scripts for data processing and model training._

---

## 🔍 _Features_

### 1. **Shot and Pose Analysis**

#### **Shot Counting**
<p align="center">
    <img src="./static/img/analysis_result.PNG">
</p>

Analyze basketball shots from the input video, determining successful and missed shots. Keypoints in different colors represent:

- **Blue**: _Detected basketball in normal status_
- **Purple**: _Undetermined shot_
- **Green**: _Successful shot_
- **Red**: _Missed shot_

#### **Pose Analysis**
<p align="center">
    <img src="./static/img/curry_pose.gif" width="800" height="450">
</p>

Using [OpenPose](https://github.com/CMU-Perceptual-Computing-Lab/openpose), the project analyzes the player's elbow and knee angles during a shot, helping determine release angles and times.

### 2. **Shot Detection**
<p align="center">
    <img src="./static/img/detection.PNG">
</p>

This feature visualizes shot detection, showing confidence levels and coordinates for each detection.

### 3. **Detection API**

_The project includes a REST API for detection, allowing you to submit images via a **POST** request and receive a JSON response with detected keypoints and other data._

```bash
POST /detection_json
```
- **KEY**: _image_
- **VALUE**: _Input image_

<p align="center">
    <img src="./static/img/API.PNG" width="861.6" height="649.6">
</p>

### 4. **Detection Model**
_The model is based on the **Faster R-CNN** architecture, trained on the **COCO dataset**. For more details, refer to the [TensorFlow Model Zoo](https://github.com/tensorflow/models/blob/master/research/object_detection/g3doc/detection_model_zoo.md#coco-trained-models)._

<p align="center">
    <img src="https://jkjung-avt.github.io/assets/2018-03-30-making-frcn-faster/FRCN_architecture.png" width="558" height="560.5">
</p>

---

## 🔧 _Future Plans_

- [ ] _Transition the model to YOLOv4 for better performance._
- [ ] _Implement SORT tracking algorithm to filter false detections._
- [ ] _Improve visualization features for clearer results._
- [ ] _Optimize efficiency for better web app integration._

---

## 🤝 _Contributing_

_We welcome contributions from the community! Here’s how you can get involved:_
1. _**Fork the repository**_
2. _**Create a branch**: `git checkout -b feature/your-feature-name`_
3. _**Commit your changes**: `git commit -m 'Add some feature'`_
4. _**Push to the branch**: `git push origin feature/your-feature-name`_
5. _**Open a Pull Request**_

For more information on contributing, visit [Make A Pull Request](http://makeapullrequest.com).
