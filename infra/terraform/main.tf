terraform {
    required_providers{
        google = {
            source = "hashicorp/google"
            version = "~> 5.0"
        }
    }
}

# Configure the Google Cloud provider
provider "google" {
    project = var.project_id
    region  = var.region
    zone = var.zone
}

# Create a VPC network with auto subnet creation (virtual private cloud)
resource "google_compute_network" "cloudeco_vpc" {
    name                    = "cloudeco-vpc"
    auto_create_subnetworks = true
}

# Allow SSH traffic from anywhere
resource "google_compute_firewall" "allow_ssh" {
    name    = "cloudeco-allow-ssh"
    network = google_compute_network.cloudeco_vpc.name
    allow {
        protocol = "tcp"
        ports    = ["22"]
    }
    source_ranges = ["0.0.0.0/0"]
}

# Allow Kubernetes API server and node communication ports
resource "google_compute_firewall" "allow_k8s" {
    name    = "cloudeco-allow-k8s"
    network = google_compute_network.cloudeco_vpc.name
    allow {
        protocol = "tcp"
        ports    = [
            "6443", # Kubernetes API server
            "2379-2380", # etcd server client API
            "10250", # Kubelet API
            "10256", 
            "10257",
            "10259",
            "30000-32767" # NodePort services
        ]
    }
    source_ranges = ["0.0.0.0/0"]
}

# Allow Weave Net communication ports.
resource "google_compute_firewall" "allow_weave" {
    name    = "cloudeco-allow-weave"
    network = google_compute_network.cloudeco_vpc.name
    allow {
        protocol = "tcp"
        ports    = ["6783"] # Weave Net communication port
    }
    allow {
        protocol = "udp"
        ports = [ "6783-6784" ]
    }
    source_ranges = ["0.0.0.0/0"]
}

# Creating a Compute Engine instance for the Kubernetes master node.
resource "google_compute_instance" "master" {
    name         = "cloudeco-master"
    machine_type = var.machine_type
    zone         = var.zone

    tags = ["k8s-master"] 

    # Configure the boot disk with the specified image and size.
    boot_disk {
        initialize_params {
            image = var.vm_image
            size = 30
        }
    }

    # Configure the network interface to connect to the VPC and allow external access.
    network_interface {
        network = google_compute_network.cloudeco_vpc.name
        access_config {}
    }

    # Configure the startup script to set up SSH access.
    metadata = {
        ssh-keys = "ubuntu:${file(var.public_key_path)}"
    }
}


# Creating Compute Engine instances for the Kubernetes worker nodes.
resource "google_compute_instance" "workers" {
    count        = var.worker_count
    name         = "cloudeco-worker-${count.index + 1}"
    machine_type = var.machine_type
    zone         = var.zone

    tags = ["k8s-worker"] 

    # Configure the boot disk with the specified image and size.
    boot_disk {
        initialize_params {
            image = var.vm_image
            size = 30
        }
    }

    # Configure the network interface to connect to the VPC and allow external access.
    network_interface {
        network = google_compute_network.cloudeco_vpc.name
        access_config {}
    }

    # Configure the startup script to set up SSH access.
    metadata = {
        ssh-keys = "ubuntu:${file(var.public_key_path)}"
    }
}