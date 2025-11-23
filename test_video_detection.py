#!/usr/bin/env python
"""
Test automatizado para validar la detección de tiros en videos específicos.
"""
import os
import sys
import cv2
import numpy as np
import tensorflow.compat.v1 as tf
from src.config import shooting_result
from src.utils import detect_shot, tensorflow_init, openpose_init

# Configure matplotlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

tf.disable_v2_behavior()

def reset_shooting_result():
    """Reset all shooting result counters"""
    shooting_result['attempts'] = 0
    shooting_result['made'] = 0
    shooting_result['miss'] = 0
    shooting_result['avg_elbow_angle'] = 0
    shooting_result['avg_knee_angle'] = 0
    shooting_result['avg_release_angle'] = 0
    shooting_result['avg_ballInHand_time'] = 0

def test_video(video_path, expected_attempts, expected_made, expected_miss):
    """
    Test a video and validate the results match expected values.
    
    Args:
        video_path: Path to video file
        expected_attempts: Expected number of attempts
        expected_made: Expected number of successful shots
        expected_miss: Expected number of missed shots
    
    Returns:
        bool: True if test passes, False otherwise
    """
    print(f"\n{'='*60}")
    print(f"🧪 Testing: {os.path.basename(video_path)}")
    print(f"{'='*60}")
    
    # Reset counters
    reset_shooting_result()
    
    # Initialize
    datum, opWrapper = openpose_init()
    detection_graph, image_tensor, boxes, scores, classes, num_detections = tensorflow_init()
    
    # Open video
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ ERROR: Could not open video: {video_path}")
        return False
    
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    print(f"📹 Video info: {width}x{height} @ {fps} fps")
    
    trace = np.full((height, width, 3), 255, np.uint8)
    fig = plt.figure()
    
    # Initialize detection objects
    previous = {
        'ball': np.array([0, 0]),
        'hoop': np.array([0, 0, 0, 0]),
        'hoop_height': 0
    }
    during_shooting = {
        'isShooting': False,
        'balls_during_shooting': [],
        'release_angle_list': [],
        'release_point': []
    }
    shooting_pose = {
        'ball_in_hand': False,
        'elbow_angle': 370,
        'knee_angle': 370,
        'ballInHand_frames': 0,
        'elbow_angle_list': [],
        'knee_angle_list': [],
        'ballInHand_frames_list': []
    }
    shot_result = {
        'displayFrames': 0,
        'release_displayFrames': 0,
        'judgement': "",
        'cooldown_frames': 0
    }
    
    config = tf.ConfigProto()
    config.gpu_options.allow_growth = True
    config.gpu_options.per_process_gpu_memory_fraction = 0.25
    config.allow_soft_placement = True
    config.log_device_placement = False
    
    frame_count = 0
    skip_count = 0
    
    print("🔄 Processing video...")
    
    with tf.Session(graph=detection_graph, config=config) as sess:
        while True:
            ret, img = cap.read()
            if ret == False or img is None:
                break
            
            frame_count += 1
            skip_count += 1
            
            # Process every 4 frames (same as app)
            if skip_count < 4:
                continue
            skip_count = 0
            
            detection, trace = detect_shot(
                img, trace, width, height, sess, image_tensor, boxes, scores,
                classes, num_detections, previous, during_shooting, shot_result,
                fig, datum, opWrapper, shooting_pose
            )
    
    cap.release()
    plt.close(fig)
    
    print(f"✓ Processed {frame_count} total frames")
    print(f"\n📊 Results:")
    print(f"   Attempts: {shooting_result['attempts']} (expected: {expected_attempts})")
    print(f"   Made:     {shooting_result['made']} (expected: {expected_made})")
    print(f"   Miss:     {shooting_result['miss']} (expected: {expected_miss})")
    
    # Validate results
    passed = True
    if shooting_result['attempts'] != expected_attempts:
        print(f"   ❌ FAIL: Attempts mismatch")
        passed = False
    if shooting_result['made'] != expected_made:
        print(f"   ❌ FAIL: Made shots mismatch")
        passed = False
    if shooting_result['miss'] != expected_miss:
        print(f"   ❌ FAIL: Missed shots mismatch")
        passed = False
    
    if passed:
        print(f"\n✅ TEST PASSED")
    else:
        print(f"\n❌ TEST FAILED")
    
    return passed

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("🎯 Basketball Shot Detection Tests")
    print("="*60)
    
    tests = [
        {
            'video': './static/uploads/one_score_one_miss.mp4',
            'attempts': 2,
            'made': 1,
            'miss': 1,
            'description': 'One successful shot and one miss'
        }
    ]
    
    results = []
    
    for test in tests:
        if not os.path.exists(test['video']):
            print(f"\n⚠️  SKIP: Video not found: {test['video']}")
            continue
        
        print(f"\n📝 Test: {test['description']}")
        passed = test_video(test['video'], test['attempts'], test['made'], test['miss'])
        results.append({
            'name': os.path.basename(test['video']),
            'passed': passed
        })
    
    # Summary
    print(f"\n\n{'='*60}")
    print("📋 Test Summary")
    print(f"{'='*60}")
    
    total = len(results)
    passed = sum(1 for r in results if r['passed'])
    failed = total - passed
    
    for result in results:
        status = "✅ PASS" if result['passed'] else "❌ FAIL"
        print(f"  {status} - {result['name']}")
    
    print(f"\nTotal: {total} | Passed: {passed} | Failed: {failed}")
    
    if failed > 0:
        print("\n❌ Some tests failed!")
        sys.exit(1)
    else:
        print("\n✅ All tests passed!")
        sys.exit(0)

if __name__ == '__main__':
    main()

