# Honeynet
Honeynet framework for a working Honeypot, powered by docker containers, mainly using cowrie, vsftpd, and vulnerable web service


### Environment Learning
A pre-defined topology is decided since currently I didn't have a business network to scan and map out. 

A python script reads the mapped out data and creates a YAML file with ports mapped to the host machine.

### Honeynet Deploy
Contains Dockerfiles for each vulnerable services. Upon booting up of the honeynet, these containers will be spawned.

A cronjob is set to create a false network within the containers. This will simulate real life networks thus adding another layer of obscurity to the honeynet.

### GGHM Model
Work pending.

### Deception Control
Work pending.

### Logs Analysis
Capturing and filtering out the noise made by the scheduled tasks(cronjobs) and only show attacker movements as well as send inputs to GGHM to predict the next possible state, for lateral movement space.

Final attacker moments will be parsed in the pcapfile ready to be analysed by security researchers.