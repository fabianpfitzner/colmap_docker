#!/bin/bash
#
# COLMAP 3D Reconstruction Pipeline
#
# This script processes all projects in the projects directory:
# 1. Extracts frames from video files
# 2. Runs COLMAP reconstruction pipeline (feature extraction, matching, mapping)
# 3. Generates dense 3D point clouds
#
# The script processes projects sequentially. Each project should have:
#   - videos/ directory with .mp4 or .MP4 files
#   - extracted_frames/ will be created by video2img.py
#   - colmap/ will be created to store reconstruction results
#

# ==================== STEP 1: FRAME EXTRACTION ====================
# Extract every 30th frame from all videos in all projects
# Adjust --x_frame parameter to control sampling rate:
#   - Lower values = more frames = better quality but slower
#   - Higher values = fewer frames = faster but potentially lower quality
python /home/drone-reconstruction/scripts/video2img.py --x_frame 30

# ==================== STEP 2: COLMAP RECONSTRUCTION ====================
# Process each project directory
PROJECTS_PATH=/home/drone-reconstruction/projects
for project_path in $PROJECTS_PATH/*/
do
	# Setup paths for this project
	dataset_path=$project_path/colmap
	mkdir $dataset_path
	image_path=$project_path/extracted_frames
	database_path=$dataset_path/database.db

	# ------------------------------------------------------------------
	# Feature Extraction: Detect and describe SIFT features in images
	# ------------------------------------------------------------------
	# --ImageReader.single_camera 1: Assumes all images from same camera
	# --SiftExtraction.use_gpu 1: Use GPU for faster processing
	colmap feature_extractor \
		--database_path $database_path \
		--image_path $image_path \
		--ImageReader.single_camera 1 \
		--SiftExtraction.use_gpu 1

	# ------------------------------------------------------------------
	# Feature Matching: Match features between all image pairs
	# ------------------------------------------------------------------
	# Uses exhaustive matching (all pairs) - suitable for smaller datasets
	# For larger datasets, consider sequential_matcher or vocab_tree_matcher
	colmap exhaustive_matcher \
		--database_path $database_path \
		--SiftMatching.use_gpu 1

	# ------------------------------------------------------------------
	# Sparse Reconstruction: Estimate camera poses and 3D points
	# ------------------------------------------------------------------
	mkdir $dataset_path/sparse

	colmap mapper \
		--database_path $database_path \
		--image_path $image_path \
		--output_path $dataset_path/sparse

	# ------------------------------------------------------------------
	# Dense Reconstruction: Prepare images for multi-view stereo
	# ------------------------------------------------------------------
	mkdir $dataset_path/dense

	# Undistort images and prepare for dense reconstruction
	# --max_image_size 6000: Maximum dimension for undistorted images
	colmap image_undistorter \
		--image_path $image_path \
		--input_path $dataset_path/sparse/0 \
		--output_path $dataset_path/dense \
		--output_type COLMAP \
		--max_image_size 6000

	# ------------------------------------------------------------------
	# Patch Match Stereo: Compute depth and normal maps
	# ------------------------------------------------------------------
	# --PatchMatchStereo.geom_consistency true: Enforce geometric consistency
	colmap patch_match_stereo \
		--workspace_path $dataset_path/dense \
		--workspace_format COLMAP \
		--PatchMatchStereo.geom_consistency true

	# ------------------------------------------------------------------
	# Stereo Fusion: Merge depth maps into single dense point cloud
	# ------------------------------------------------------------------
	# Output: fused.ply (dense 3D point cloud)
	colmap stereo_fusion \
		--workspace_path $dataset_path/dense \
		--workspace_format COLMAP \
		--input_type geometric \
		--output_path $dataset_path/dense/fused.ply

	# ------------------------------------------------------------------
	# OPTIONAL: Meshing algorithms (currently disabled)
	# ------------------------------------------------------------------
	# Uncomment to generate 3D meshes from the point cloud

	# Poisson surface reconstruction (good for smooth, watertight meshes)
#	colmap poisson_mesher \
#		--input_path $dataset_path/dense/fused.ply \
#		--output_path $dataset_path/dense/meshed-poisson.ply

	# Delaunay triangulation (preserves point cloud structure)
#	colmap delaunay_mesher \
#		--input_path $dataset_path/dense \
#		--output_path $dataset_path/dense/meshed-delaunay.ply
done
