# variables.tf
variable "network_name" {
  type    = string
  default = "helpdesk_net"
}

variable "flask_replicas" {
  type    = number
  default = 3
}

# outputs.tf
output "helpdesk_network_name" {
  value = docker_network.helpdesk_net.name
}