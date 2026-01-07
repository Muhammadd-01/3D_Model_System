/**
 * Blender Service
 * Handles spawning Blender processes and managing renders
 */

const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs').promises;
const { v4: uuidv4 } = require('uuid');

class BlenderService {
    constructor() {
        this.blenderPath = process.env.BLENDER_PATH || 'blender';
        this.projectPath = path.resolve(process.env.BLENDER_PROJECT_PATH || '../blender/assets/models/mannequin_base.blend');
        this.scriptsPath = path.resolve(process.env.BLENDER_SCRIPTS_PATH || '../blender/scripts');
        this.outputPath = path.resolve(process.env.RENDER_OUTPUT_PATH || '../blender/output');
        this.uploadPath = path.resolve(process.env.UPLOAD_PATH || '../blender/assets/textures/uploaded');
    }

    /**
     * Generate a unique output name
     * @returns {string} Unique name for output files
     */
    generateOutputName() {
        return `render_${Date.now()}_${uuidv4().slice(0, 8)}`;
    }

    /**
     * Build the render configuration JSON
     * @param {Object} job - The render job data
     * @param {Object} texturePaths - Resolved texture file paths
     * @returns {Object} Configuration for Blender script
     */
    buildConfig(job, texturePaths) {
        const outputName = this.generateOutputName();

        return {
            output_path: this.outputPath,
            output_name: outputName,
            type: job.type || 'image',
            textures: {
                kameez: texturePaths.kameez || null,
                trouser: texturePaths.trouser || null,
                dupatta: texturePaths.dupatta || null
            },
            colors: {
                kameez: job.config?.colors?.kameez || '#FFFFFF',
                trouser: job.config?.colors?.trouser || '#FFFFFF',
                dupatta: job.config?.colors?.dupatta || '#FFFFFF'
            },
            pose: job.config?.pose || 'standing_relaxed',
            drape: job.config?.drape || 'over_shoulder',
            quality: job.config?.quality || 'medium',
            video_duration: job.config?.videoDuration || 5
        };
    }

    /**
     * Write configuration to a temporary JSON file
     * @param {Object} config - Configuration object
     * @returns {Promise<string>} Path to the config file
     */
    async writeConfigFile(config) {
        const configPath = path.join(this.outputPath, `config_${config.output_name}.json`);
        await fs.mkdir(this.outputPath, { recursive: true });
        await fs.writeFile(configPath, JSON.stringify(config, null, 2));
        return configPath;
    }

    /**
     * Clean up temporary config file
     * @param {string} configPath - Path to config file
     */
    async cleanupConfig(configPath) {
        try {
            await fs.unlink(configPath);
        } catch (error) {
            console.warn(`Failed to clean up config file: ${error.message}`);
        }
    }

    /**
     * Execute Blender render
     * @param {Object} job - The render job
     * @param {Object} texturePaths - Resolved texture paths
     * @param {Function} onProgress - Progress callback
     * @returns {Promise<Object>} Render result
     */
    async render(job, texturePaths, onProgress = () => { }) {
        const config = this.buildConfig(job, texturePaths);
        const configPath = await this.writeConfigFile(config);

        const renderScript = path.join(this.scriptsPath, 'render_engine.py');

        return new Promise((resolve, reject) => {
            console.log(`[BlenderService] Starting render for job ${job.jobId}`);
            console.log(`[BlenderService] Blender: ${this.blenderPath}`);
            console.log(`[BlenderService] Project: ${this.projectPath}`);
            console.log(`[BlenderService] Script: ${renderScript}`);
            console.log(`[BlenderService] Config: ${configPath}`);

            const args = [
                '--background',
                this.projectPath,
                '--python',
                renderScript,
                '--',
                configPath
            ];

            const blenderProcess = spawn(this.blenderPath, args, {
                cwd: this.scriptsPath,
                env: { ...process.env, PYTHONIOENCODING: 'utf-8' }
            });

            let stdout = '';
            let stderr = '';
            let lastProgress = 0;

            blenderProcess.stdout.on('data', (data) => {
                const output = data.toString();
                stdout += output;

                // Parse progress from Blender output
                const progressMatch = output.match(/(\d+)%/);
                if (progressMatch) {
                    const progress = parseInt(progressMatch[1]);
                    if (progress > lastProgress) {
                        lastProgress = progress;
                        onProgress(progress, `Rendering: ${progress}%`);
                    }
                }

                // Parse step information
                const stepMatch = output.match(/\[Step (\d+)\/(\d+)\] (.+)/);
                if (stepMatch) {
                    const currentStep = parseInt(stepMatch[1]);
                    const totalSteps = parseInt(stepMatch[2]);
                    const message = stepMatch[3];
                    const progress = Math.round((currentStep / totalSteps) * 100);
                    onProgress(Math.min(progress, 95), message);
                }

                console.log(`[Blender] ${output.trim()}`);
            });

            blenderProcess.stderr.on('data', (data) => {
                stderr += data.toString();
                console.error(`[Blender Error] ${data.toString().trim()}`);
            });

            blenderProcess.on('close', async (code) => {
                // Clean up config file
                await this.cleanupConfig(configPath);

                if (code === 0) {
                    // Read result file
                    const resultPath = path.join(this.outputPath, 'result.json');

                    try {
                        const resultData = await fs.readFile(resultPath, 'utf8');
                        const result = JSON.parse(resultData);

                        if (result.success && result.output) {
                            const outputFile = result.output;
                            const stats = await fs.stat(outputFile);

                            resolve({
                                success: true,
                                output: {
                                    path: outputFile,
                                    url: `/renders/${path.basename(outputFile)}`,
                                    size: stats.size,
                                    dimensions: { width: 1080, height: 1920 }
                                }
                            });
                        } else {
                            reject(new Error(result.errors?.join(', ') || 'Render failed'));
                        }

                        // Clean up result file
                        await fs.unlink(resultPath).catch(() => { });

                    } catch (error) {
                        // Fallback: check for output file directly
                        const expectedOutput = job.type === 'video'
                            ? path.join(this.outputPath, `${config.output_name}.mp4`)
                            : path.join(this.outputPath, `${config.output_name}.png`);

                        try {
                            const stats = await fs.stat(expectedOutput);
                            resolve({
                                success: true,
                                output: {
                                    path: expectedOutput,
                                    url: `/renders/${path.basename(expectedOutput)}`,
                                    size: stats.size,
                                    dimensions: { width: 1080, height: 1920 }
                                }
                            });
                        } catch {
                            reject(new Error(`Render completed but output not found: ${error.message}`));
                        }
                    }
                } else {
                    reject(new Error(`Blender process exited with code ${code}. ${stderr}`));
                }
            });

            blenderProcess.on('error', (error) => {
                this.cleanupConfig(configPath);
                reject(new Error(`Failed to spawn Blender: ${error.message}`));
            });

            // Set timeout
            const timeout = parseInt(process.env.RENDER_TIMEOUT) || 600000;
            setTimeout(() => {
                blenderProcess.kill('SIGTERM');
                reject(new Error(`Render timeout exceeded (${timeout / 1000}s)`));
            }, timeout);
        });
    }

    /**
     * Validate that Blender is accessible
     * @returns {Promise<boolean>} Whether Blender is available
     */
    async validateBlender() {
        return new Promise((resolve) => {
            const blender = spawn(this.blenderPath, ['--version']);

            blender.on('close', (code) => {
                resolve(code === 0);
            });

            blender.on('error', () => {
                resolve(false);
            });

            // Timeout after 5 seconds
            setTimeout(() => {
                blender.kill();
                resolve(false);
            }, 5000);
        });
    }

    /**
     * Get Blender version
     * @returns {Promise<string>} Blender version string
     */
    async getVersion() {
        return new Promise((resolve, reject) => {
            const blender = spawn(this.blenderPath, ['--version']);
            let output = '';

            blender.stdout.on('data', (data) => {
                output += data.toString();
            });

            blender.on('close', (code) => {
                if (code === 0) {
                    const match = output.match(/Blender (\d+\.\d+\.\d+)/);
                    resolve(match ? match[1] : 'Unknown');
                } else {
                    reject(new Error('Failed to get Blender version'));
                }
            });

            blender.on('error', (error) => {
                reject(error);
            });
        });
    }
}

module.exports = new BlenderService();
