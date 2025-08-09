from aws_cdk import (
    Stack,
    aws_ec2 as ec2,
    aws_iam as iam
)
from constructs import Construct

class PorygonCdkStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        vpc = ec2.Vpc.from_lookup(self, "Default VPC", is_default=True)
        
        controller_security_group = ec2.SecurityGroup(self, "kubernetesSecurityGroup", vpc =vpc, description="Allow Kubernetes Security Group", allow_all_outbound=True)
        worker_security_group = ec2.SecurityGroup(self, "KubernetesWorkerSecurityGroup", vpc=vpc, description="Allow Worker Node Security Group",  allow_all_outbound=True)
        
        controller_security_group.add_ingress_rule(ec2.Peer.any_ipv4(), ec2.Port.tcp(22), "Allow SSH")
        controller_security_group.add_ingress_rule(ec2.Peer.any_ipv4(), ec2.Port.tcp(6443), "Kubernetes API Server, Source: Worker Nodes and user ip")
        controller_security_group.add_ingress_rule(ec2.Peer.any_ipv4(), ec2.Port.tcp_range(2379, 2380), "etcd database, Source Master Node Only")
        controller_security_group.add_ingress_rule(ec2.Peer.any_ipv4(), ec2.Port.tcp_range(10250, 10259), "kubelet, controller-manager, scheduler, Source: Worker Nodes")
        controller_security_group.add_ingress_rule(ec2.Peer.any_ipv4(), ec2.Port.udp(8285), "Flannel networking, Source: Worker Nodes")
        controller_security_group.add_ingress_rule(ec2.Peer.any_ipv4(), ec2.Port.udp(8472), "Flannel VXLAN, Source: Worker Nodes")
        controller_security_group.add_ingress_rule(ec2.Peer.any_ipv4(), ec2.Port.tcp(3000), "Allow for Grafana")
        controller_security_group.add_ingress_rule(ec2.Peer.any_ipv4(), ec2.Port.tcp(3100), "Allow for Loki")
        
        worker_security_group.add_ingress_rule(ec2.Peer.any_ipv4(), ec2.Port.tcp(22), "Allow SSH")
        worker_security_group.add_ingress_rule(ec2.Peer.any_ipv4(), ec2.Port.tcp(6443), "Allows API Server")
        worker_security_group.add_ingress_rule(ec2.Peer.any_ipv4(), ec2.Port.tcp(10250), "kubelet health check, Source: Master Node")
        worker_security_group.add_ingress_rule(ec2.Peer.any_ipv4(), ec2.Port.tcp(6783), "Weave networking (if used), source: Worker Nodes")
        worker_security_group.add_ingress_rule(ec2.Peer.any_ipv4(), ec2.Port.tcp_range(30000, 32767), "NodePort services, Source Public/LoadBalancer")
        worker_security_group.add_ingress_rule(ec2.Peer.any_ipv4(), ec2.Port.udp(8285), "Flannel networking, Source: Worker Nodes")
        worker_security_group.add_ingress_rule(ec2.Peer.any_ipv4(), ec2.Port.udp(8472), "Flannel VXLAN, source: Worker Nodes")
        
        role = iam.Role(
            self, "kubernetesNodeRole",
            assumed_by=iam.ServicePrincipal("ec2.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name("AmazonSSMManagedInstanceCore")
            ]
        )
        
        with open('./assets/kubernetes/controller-node.sh', 'r') as file:
            controller_script = file.read()
        controller_user_script = ec2.UserData.for_linux()
        controller_user_script.add_commands(controller_script)
        
        with open('./assets/docker-setup.sh') as file:
            docker_setup_script = file.read()
        controller_user_script.add_commands(docker_setup_script)
        
        with open('./assets/kubernetes/worker-node.sh', 'r') as file:
            worker_script = file.read()
        worker_user_script = ec2.UserData.for_linux()
        worker_user_script.add_commands(worker_script)
        
        ami = ec2.MachineImage.latest_amazon_linux2023()
        
        controller = ec2.Instance(
            self, "ControllerNode",
            vpc=vpc,
            instance_type=ec2.InstanceType("t3.medium"),
            machine_image=ami,
            security_group=controller_security_group,
            role=role,
            user_data=controller_user_script
        )
        
        for i in range(2):
            ec2.Instance(
                self, f"WorkerNode{i+1}",
                vpc=vpc,
                instance_type=ec2.InstanceType("t3.medium"),
                machine_image=ami,
                security_group=worker_security_group,
                role=role,
                user_data=worker_user_script
            )
        
        
