resource "docker_network" "helpdesk_net" {
  name = var.network_name
}

resource "null_resource" "stack_manifest" {
  triggers = {
    project      = "helpdesk-it"
    group        = "3"
    replicas     = tostring(var.flask_replicas)
    endpoint     = "POST /lapor"
    vault_policy = "least-privilege"
  }
}