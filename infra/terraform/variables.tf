variable "project_id" {
  description = "GCP Project ID"
  type = string
}

variable "region" {
  description = "GCP Region"
  type = string
}

variable "zone" {
  description = "GCP Zone"
  type = string
}

variable "machine_type" {
  description = "Machine type: 4vCPU, 8GB RAM"
  type = string
  default = "e2-custom-4-8192"
}

variable "vm_image" {
    description = "Ubuntu 22.04 LTS image for kubernetes nodes"
    type = string
    default = "ubuntu-os-cloud/ubuntu-2204-lts"
}

variable "worker_count" {
    description = "Number of worker nodes in the Kubernetes cluster"
    type = number
}

variable "ssh_user" {
    description = "SSH username for the Kubernetes nodes"
    type = string
    default = "ubuntu"
}

variable "public_key_path" {
    description = "Path to the public SSH key for accessing the Kubernetes nodes"
    type = string
}

