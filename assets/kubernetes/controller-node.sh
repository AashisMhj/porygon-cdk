
sudo setenforce 0
sudo sed -i 's/^SELINUX=enforcing$/SELINUX=permissive/' /etc/selinux/config
# disable swap
sudo swapoff -a
sudo sed -i '/swap/d' /etc/fstab

sudo cat <<EOF | sudo tee /etc/sysctl.d/k8s.conf
net.ipv4.ip_forward = 1
net.bridge.bridge-nf-call-ip6tables = 1
net.bridge.bridge-nf-call-iptables = 1
EOF
sudo sysctl --system
sysctl net.ipv4.ip_forward # verify net.ipv4.ip_forward is set to 1


sudo yum install -y containerd
sudo mkdir -p /etc/containerd
containerd config default | sudo tee /etc/containerd/config.toml
sudo sed -i 's/SystemdCgroup = false/SystemdCgroup = true/' /etc/containerd/config.toml

sudo systemctl restart containerd
sudo systemctl enable containerd


sudo cat <<EOF | sudo tee /etc/yum.repos.d/kubernetes.repo
[kubernetes]
name=Kubernetes
baseurl=https://pkgs.k8s.io/core:/stable:/v1.32/rpm/
enabled=1
gpgcheck=1
gpgkey=https://pkgs.k8s.io/core:/stable:/v1.32/rpm/repodata/repomd.xml.key
exclude=kubelet kubeadm kubectl cri-tools kubernetes-cni
EOF

sudo yum install -y kubelet kubeadm kubectl --disableexcludes=kubernetes
sudo systemctl enable --now kubelet

sudo kubeadm config images pull ## optional
sudo kubeadm init --pod-network-cidr=192.168.0.0/16
## setup kubectl for current user
mkdir -p /home/ec2-user/.kube
sudo cp -i /etc/kubernetes/admin.conf /home/ec2-user/.kube/config
sudo chown ec2-user:ec2-user /home/ec2-user/.kube/config
# install cni
kubectl apply -f https://docs.projectcalico.org/manifests/calico.yaml

# sudo kubeadm token create --print-join-command
# sudo kubeadm join 172.31.12.231:6443 --token isq7rf.0qt1m6kf21k1ryw3 --discovery-token-ca-cert-hash sha256:bf90972514a85017c8ebc5a5461ed3ac42687580a80948793902755740618a
