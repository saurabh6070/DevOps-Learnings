# 🔑 Git First-Time Setup and SSH Key

git --version
ssh-keygen -t ed25519
git config --global user.name "Your Name"
git config --global user.email "you@example.com"

cat .ssh/id_ed25519.pub
ssh-ed25519 AAAA...your-public-key... you@your-computer

Now copy this public key into Github profile, Settings -> SSH keys

To verify,
ssh -T git@github.com
Output :-
Warning: Permanently added 'github.com' (ED25519) to the list of known hosts.
X11 forwarding request failed on channel 0
Hi your-username! You've successfully authenticated, but GitHub does not provide shell access.
