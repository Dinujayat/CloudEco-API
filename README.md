# CloudEco Wildfire Detection API

This project deploys a cloud-native machine learning API for wildfire detection using FastAPI, Docker, Kubernetes, Terraform, and Ansible.
The system performs image-based object detection using a YOLO model and supports prediction and annotation endpoints.

To access the current deployed API endpoints use the below(payload JSON {"uuid": "str","image": "base64"}), 

    http://35.189.62.149:30007/api/annotate    - first request may take some time (1.2s). / try resending request.
    http://35.189.62.149:30007/api/predict

---

## Deployment Instructions (One Command)

The entire infrastructure provisioning and deployment is automated.

Run the following command from the root directory:

```bash
./deploy-all.sh
