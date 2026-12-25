mock_provider "digitalocean" {}

variables {
  layer    = "foundation"
  region   = "tor1"
  ip_range = "10.78.0.0/24"
}

run "name_follows_layer_region_role" {
  command = plan
  assert {
    condition     = digitalocean_vpc.this.name == "foundation-tor1-vpc"
    error_message = "VPC name must be <layer>-<region>-vpc."
  }
  assert {
    condition     = digitalocean_vpc.this.region == "tor1"
    error_message = "VPC must be created in the requested region."
  }
}

run "rejects_public_range" {
  command = plan
  variables {
    ip_range = "8.8.8.0/24"
  }
  expect_failures = [var.ip_range]
}

# 172.16.0.0/12 ends at 172.31.255.255, so the two /24s either side of that
# edge pin the boundary: the last private one passes, the first public one fails.
run "accepts_the_last_private_172_range" {
  command = plan
  variables {
    ip_range = "172.31.0.0/24"
  }
  assert {
    condition     = digitalocean_vpc.this.ip_range == "172.31.0.0/24"
    error_message = "172.31.0.0/24 is inside 172.16.0.0/12 and must be accepted."
  }
}

run "rejects_the_first_public_range_after_172_16_slash_12" {
  command = plan
  variables {
    ip_range = "172.32.0.0/24"
  }
  expect_failures = [var.ip_range]
}

# The prefix length matters as much as the first octets: 192.168.0.0/15 starts
# with a private address but also covers 192.169.0.0/16, which is public.
run "rejects_a_range_wider_than_slash_16" {
  command = plan
  variables {
    ip_range = "192.168.0.0/15"
  }
  expect_failures = [var.ip_range]
}

run "accepts_the_widest_range_slash_16" {
  command = plan
  variables {
    ip_range = "192.168.0.0/16"
  }
  assert {
    condition     = digitalocean_vpc.this.ip_range == "192.168.0.0/16"
    error_message = "A /16 is the widest range the module takes and must be accepted."
  }
}

run "accepts_the_narrowest_range_slash_28" {
  command = plan
  variables {
    ip_range = "10.78.0.0/28"
  }
  assert {
    condition     = digitalocean_vpc.this.ip_range == "10.78.0.0/28"
    error_message = "A /28 is the narrowest range the module takes and must be accepted."
  }
}

run "rejects_a_range_narrower_than_slash_28" {
  command = plan
  variables {
    ip_range = "10.78.0.0/29"
  }
  expect_failures = [var.ip_range]
}

run "rejects_a_host_address_instead_of_the_network_address" {
  command = plan
  variables {
    ip_range = "10.78.0.5/24"
  }
  expect_failures = [var.ip_range]
}

run "rejects_malformed_range" {
  command = plan
  variables {
    ip_range = "not-a-cidr"
  }
  expect_failures = [var.ip_range]
}

# resource_key goes into the name; the region argument always takes the region.
run "resource_key_changes_the_name_not_the_region" {
  command = plan
  variables {
    resource_key = "tor1-b"
  }
  assert {
    condition     = digitalocean_vpc.this.name == "foundation-tor1-b-vpc"
    error_message = "A resource_key must replace the region in the name."
  }
  assert {
    condition     = digitalocean_vpc.this.region == "tor1"
    error_message = "The VPC must still be created in the real region."
  }
}

run "an_empty_resource_key_means_the_region" {
  command = plan
  variables {
    resource_key = ""
  }
  assert {
    condition     = digitalocean_vpc.this.name == "foundation-tor1-vpc"
    error_message = "An empty resource_key must leave the name as before."
  }
}

run "rejects_a_bad_resource_key" {
  command = plan
  variables {
    resource_key = "Not Valid"
  }
  expect_failures = [var.resource_key]
}
