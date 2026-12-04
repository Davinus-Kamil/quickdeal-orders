# B8 Hashing vs Encryption
1. Hashing is one-way: you cannot get the password back from the hash; encryption is two-way: the original data can be recovered with a key.
2. In QuickDeal, passwords use hashing (PBKDF2 + random salt), because we only need to check a password, never read it. Salt makes two users with the same password get different hashes.
3. Encryption would belong to data we must read back later (for example customer data at rest, or HTTPS in transit if this became a web service). Not implemented in this mini project.
