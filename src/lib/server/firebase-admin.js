// src/lib/server/firebase-admin.js
import { initializeApp, cert } from 'firebase-admin/app';
import { getFirestore } from 'firebase-admin/firestore';
import { getStorage } from 'firebase-admin/storage';
import { readFileSync } from 'fs';
import { join } from 'path';

const serviceAccount = JSON.parse(
    readFileSync(join(process.cwd(), 'questionbank-a6803-firebase-adminsdk-fbsvc-ddccebc52f.json'), 'utf8')
);

export const app = initializeApp({
    credential: cert(serviceAccount),
    storageBucket: 'questionbank-a6803.firebasestorage.app'
});

export const db = getFirestore();
export const storage = getStorage();