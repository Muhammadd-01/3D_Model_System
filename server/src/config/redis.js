/**
 * Redis Configuration for Bull Queue
 * Handles Redis connection for the job queue system
 */

const Redis = require('ioredis');

/**
 * Create Redis connection for Bull queue
 * @returns {Redis} Redis client instance
 */
const createRedisClient = () => {
    const client = new Redis({
        host: process.env.REDIS_HOST || 'localhost',
        port: parseInt(process.env.REDIS_PORT) || 6379,
        maxRetriesPerRequest: null, // Required for Bull
        enableReadyCheck: false,
        retryDelayOnFailover: 100,
        retryDelayOnClusterDown: 100,
        retryDelayOnTryAgain: 100,
    });

    client.on('connect', () => {
        console.log('✅ Redis Connected');
    });

    client.on('error', (err) => {
        console.error(`Redis Error: ${err.message}`);
    });

    client.on('close', () => {
        console.warn('Redis connection closed');
    });

    return client;
};

/**
 * Redis connection options for Bull queue
 */
const redisConfig = {
    host: process.env.REDIS_HOST || 'localhost',
    port: parseInt(process.env.REDIS_PORT) || 6379,
    maxRetriesPerRequest: null,
};

module.exports = { createRedisClient, redisConfig };
