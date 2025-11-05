#!/usr/bin/env python3
"""
违规行为检测识别系统 (Windows版本)
主要功能：吸烟、不戴头盔行为检测识别
实时显示检测画面
"""

import cv2
import time
import argparse
import os
import numpy as np
from datetime import datetime
import json
import threading
from pathlib import Path
from queue import Queue
from collections import defaultdict

# 检测模型相关库
try:
    import torch
    from ultralytics import YOLO
    from PIL import Image as PILImage
    from PIL import ImageDraw, ImageFont
    print("✅ 检测模型库加载成功")
except ImportError as e:
    print(f"⚠️  检测模型库导入失败: {e}")
    print("请安装必要的依赖包: pip install -r requirements.txt")
    exit(1)


class ViolationTargetTracker:
    """违规目标跟踪器，用于避免重复警报同一目标"""
    
    def __init__(self, disappear_timeout=20.0):
        self.disappear_timeout = disappear_timeout
        self.tracked_targets = {}
        self.last_cleanup_time = time.time()
        self.cleanup_interval = 5.0
        
    def generate_target_id(self, violation):
        """生成目标唯一标识符"""
        target_type = violation['type']
        bbox = violation.get('bbox', [])
        
        if len(bbox) == 4:
            x1, y1, x2, y2 = bbox
            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2
            return f"{target_type}_pos_{center_x//50}_{center_y//50}"
        
        return f"{target_type}_unknown"
    
    def should_publish_alert(self, violation):
        """判断是否应该发布警报"""
        current_time = time.time()
        target_id = self.generate_target_id(violation)
        
        if current_time - self.last_cleanup_time > self.cleanup_interval:
            self.cleanup_disappeared_targets()
            self.last_cleanup_time = current_time
        
        if target_id in self.tracked_targets:
            target_info = self.tracked_targets[target_id]
            target_info['last_seen'] = current_time
            if target_info['alert_published']:
                return False
        
        self.tracked_targets[target_id] = {
            'type': violation['type'],
            'first_seen': current_time,
            'last_seen': current_time,
            'alert_published': True,
            'violation_info': violation
        }
        
        return True
    
    def cleanup_disappeared_targets(self):
        """清理消失的目标"""
        current_time = time.time()
        targets_to_remove = []
        
        for target_id, target_info in self.tracked_targets.items():
            if current_time - target_info['last_seen'] > self.disappear_timeout:
                targets_to_remove.append(target_id)
                print(f"🗑️  清理消失目标: {target_id} (类型: {target_info['type']})")
        
        for target_id in targets_to_remove:
            del self.tracked_targets[target_id]
    
    def get_tracking_info(self):
        """获取跟踪信息用于调试"""
        return {
            'total_targets': len(self.tracked_targets),
            'targets': {tid: {
                'type': info['type'],
                'duration': time.time() - info['first_seen'],
                'last_seen_ago': time.time() - info['last_seen']
            } for tid, info in self.tracked_targets.items()}
        }


class ViolationDetectionSystem:
    def __init__(self, args):
        self.args = args
        
        # 置信度阈值
        self.smoking_conf_threshold = args.smoking_conf
        self.helmet_conf_threshold = args.helmet_conf
        
        # 显示设置
        self.show_display = not args.no_display
        
        # 相机相关
        self.cap = None
        self.frame_count = 0
        self.last_frame_time = time.time()
        self.fps = 0
        
        # 检测模型
        self.models = {}
        
        # 截图保存
        self.history_folder = "violation_history"
        self.last_screenshot_time = {}
        self.screenshot_interval = 60
        
        # 目标跟踪器
        self.target_tracker = ViolationTargetTracker(disappear_timeout=args.target_timeout)
        
        # 冷却时间控制
        self.smoking_cooldown = 10.0
        self.helmet_cooldown = 10.0
        self.last_smoking_alert_time = 0
        self.last_helmet_alert_time = 0
        
        # 警报日志
        self.alert_log_file = "violation_alerts.json"
        self.alerts_history = []
        
        # 创建必要的文件夹
        os.makedirs(self.history_folder, exist_ok=True)
        
        # 设置中文字体
        self.setup_chinese_font()
        
        # 初始化检测模型
        self.init_detection_models()
        
        # 初始化相机
        self.init_camera()
        
        print(f"🎯 置信度阈值设置:")
        print(f"   - 吸烟检测: {self.smoking_conf_threshold}")
        print(f"   - 头盔检测: {self.helmet_conf_threshold}")
        
    def init_camera(self):
        """初始化相机"""
        try:
            # 尝试打开相机
            camera_source = self.args.source
            
            # 如果source是数字字符串，转换为整数
            if camera_source.isdigit():
                camera_source = int(camera_source)
            
            self.cap = cv2.VideoCapture(camera_source)
            
            if not self.cap.isOpened():
                print(f"❌ 无法打开相机源: {self.args.source}")
                print("尝试使用默认相机...")
                self.cap = cv2.VideoCapture(0)
                
                if not self.cap.isOpened():
                    print("❌ 无法打开默认相机")
                    return False
            
            # 设置相机参数
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
            print(f"✅ 相机初始化成功: {self.args.source}")
            return True
            
        except Exception as e:
            print(f"❌ 相机初始化失败: {e}")
            return False
    
    def init_detection_models(self):
        """初始化检测模型"""
        try:
            print("🔄 正在加载检测模型...")
            print()
            
            # 详细检查CUDA可用性
            print("📊 GPU 环境检查:")
            print(f"   PyTorch 版本: {torch.__version__}")
            print(f"   CUDA 是否可用: {torch.cuda.is_available()}")
            
            if torch.cuda.is_available():
                print(f"   CUDA 版本: {torch.version.cuda}")
                print(f"   GPU 设备数量: {torch.cuda.device_count()}")
                for i in range(torch.cuda.device_count()):
                    print(f"   GPU {i}: {torch.cuda.get_device_name(i)}")
                    props = torch.cuda.get_device_properties(i)
                    print(f"      显存: {props.total_memory / 1024**3:.2f} GB")
                
                device = torch.device("cuda:0")
                self.device = device
                print()
                print(f"✅ 使用 GPU 加速: {torch.cuda.get_device_name(0)}")
            else:
                device = torch.device("cpu")
                self.device = device
                print()
                print("⚠️  CUDA 不可用，使用 CPU 模式")
                print("   检测速度可能较慢")
                print()
                print("   💡 如需启用 GPU 加速，请运行: python check_gpu.py")
                print("      查看详细的 GPU 环境诊断信息")
            
            print()
            print("🔄 加载检测模型...")
            
            # 加载吸烟检测模型
            if self.args.smoking_model and os.path.exists(self.args.smoking_model):
                self.models['smoking'] = YOLO(self.args.smoking_model)
                # 明确指定设备
                self.models['smoking'].to(device)
                # 验证模型是否在正确的设备上
                print(f"✅ 吸烟检测模型加载成功: {self.args.smoking_model}")
                print(f"   模型设备: {device}")
            else:
                print(f"❌ 吸烟检测模型文件未找到: {self.args.smoking_model}")
            
            # 加载头盔检测模型
            if self.args.helmet_model and os.path.exists(self.args.helmet_model):
                self.models['helmet'] = YOLO(self.args.helmet_model)
                # 明确指定设备
                self.models['helmet'].to(device)
                print(f"✅ 头盔检测模型加载成功: {self.args.helmet_model}")
                print(f"   模型设备: {device}")
            else:
                print(f"❌ 头盔检测模型文件未找到: {self.args.helmet_model}")
            
            print()
            
        except Exception as e:
            print(f"❌ 模型加载失败: {e}")
            import traceback
            traceback.print_exc()
    
    def setup_chinese_font(self):
        """设置中文字体"""
        try:
            font_paths = [
                "C:/Windows/Fonts/msyh.ttc",  # 微软雅黑
                "C:/Windows/Fonts/simhei.ttf",  # 黑体
                "C:/Windows/Fonts/simsun.ttc",  # 宋体
                "C:/Windows/Fonts/arial.ttf",
            ]
            
            for font_path in font_paths:
                if os.path.exists(font_path):
                    self.chinese_font = ImageFont.truetype(font_path, 20)
                    print(f"✅ 中文字体加载成功: {font_path}")
                    return True
            
            self.chinese_font = ImageFont.load_default()
            print("⚠️  使用默认字体")
            return False
            
        except Exception as e:
            print(f"❌ 字体加载失败: {e}")
            self.chinese_font = ImageFont.load_default()
            return False
    
    def draw_chinese_text(self, img, text, position, font_size=20, color=(255, 255, 255), bg_color=None):
        """在OpenCV图像上绘制中文文本"""
        try:
            img_pil = PILImage.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
            draw = ImageDraw.Draw(img_pil)
            
            try:
                font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", font_size)
            except:
                font = ImageFont.load_default()
            
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            if bg_color is not None:
                bg_position = [
                    position[0] - 2,
                    position[1] - text_height - 2,
                    position[0] + text_width + 2,
                    position[1] + 2
                ]
                draw.rectangle(bg_position, fill=bg_color)
            
            text_color = (color[2], color[1], color[0])
            
            if bg_color is None:
                stroke_color = (0, 0, 0)
                for adj in range(-1, 2):
                    for adj2 in range(-1, 2):
                        if adj != 0 or adj2 != 0:
                            draw.text((position[0] + adj, position[1] + adj2), text, 
                                    font=font, fill=stroke_color)
            
            draw.text(position, text, font=font, fill=text_color)
            
            img_cv = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)
            return img_cv
            
        except Exception as e:
            print(f"中文文本绘制失败: {e}")
            cv2.putText(img, text, position, cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
            return img
    
    def detect_violations(self, frame):
        """检测违规行为"""
        violations = []
        current_time = time.time()
        
        try:
            # 吸烟检测
            if 'smoking' in self.models:
                # 明确指定使用的设备进行推理
                results = self.models['smoking'](frame, conf=self.smoking_conf_threshold, device=self.device)
                for result in results:
                    boxes = result.boxes
                    if boxes is not None:
                        for box in boxes:
                            conf = float(box.conf[0])
                            cls = int(box.cls[0])
                            class_names = result.names
                            class_name = class_names[cls] if cls in class_names else 'unknown'
                            
                            xyxy = box.xyxy[0].cpu().numpy()
                            x1, y1, x2, y2 = map(int, xyxy)
                            
                            violation = {
                                'type': 'smoking',
                                'confidence': conf,
                                'position': [(x1 + x2) // 2, (y1 + y2) // 2],
                                'bbox': [x1, y1, x2, y2],
                                'description': f'检测到吸烟行为 (置信度: {conf:.2f})',
                                'class_name': class_name
                            }
                            violations.append(violation)
            
            # 头盔检测（检测未戴头盔）
            if 'helmet' in self.models:
                # 明确指定使用的设备进行推理
                results = self.models['helmet'](frame, conf=self.helmet_conf_threshold, device=self.device)
                for result in results:
                    boxes = result.boxes
                    if boxes is not None:
                        for box in boxes:
                            conf = float(box.conf[0])
                            cls = int(box.cls[0])
                            class_names = result.names
                            class_name = class_names[cls] if cls in class_names else 'unknown'
                            
                            # 只检测未戴头盔的情况
                            if 'no' in class_name.lower() or '未' in class_name or 'without' in class_name.lower():
                                xyxy = box.xyxy[0].cpu().numpy()
                                x1, y1, x2, y2 = map(int, xyxy)
                                
                                violation = {
                                    'type': 'no_helmet',
                                    'confidence': conf,
                                    'position': [(x1 + x2) // 2, (y1 + y2) // 2],
                                    'bbox': [x1, y1, x2, y2],
                                    'description': f'检测到未戴头盔 (置信度: {conf:.2f})',
                                    'class_name': class_name
                                }
                                violations.append(violation)
            
        except Exception as e:
            print(f"违规检测处理失败: {e}")
        
        return violations
    
    def save_violation_screenshot(self, frame, violation_type):
        """保存违规截图"""
        current_time = time.time()
        
        if violation_type in self.last_screenshot_time:
            if current_time - self.last_screenshot_time[violation_type] < self.screenshot_interval:
                return None
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{violation_type}_{timestamp}.jpg"
        filepath = os.path.join(self.history_folder, filename)
        
        try:
            cv2.imwrite(filepath, frame)
            self.last_screenshot_time[violation_type] = current_time
            print(f"📸 违规截图已保存: {filepath}")
            return filepath
        except Exception as e:
            print(f"❌ 截图保存失败: {e}")
            return None
    
    def draw_detections(self, frame, violations):
        """在画面上绘制检测结果"""
        for violation in violations:
            bbox = violation.get('bbox', [])
            if len(bbox) == 4:
                x1, y1, x2, y2 = bbox
                
                colors = {
                    'smoking': (0, 0, 255),      # 红色
                    'no_helmet': (0, 165, 255),  # 橙色
                }
                color = colors.get(violation['type'], (255, 255, 255))
                
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                
                if violation['type'] == 'smoking':
                    label = f"吸烟: {violation['confidence']:.2f}"
                elif violation['type'] == 'no_helmet':
                    label = f"未戴头盔: {violation['confidence']:.2f}"
                else:
                    label = f"{violation['type']}: {violation['confidence']:.2f}"
                
                frame = self.draw_chinese_text(frame, label, (x1, y1-30), font_size=16, color=color)
        
        return frame
    
    def save_alert_to_log(self, violation):
        """保存警报到日志文件"""
        try:
            alert_data = {
                "type": violation['type'],
                "confidence": violation['confidence'],
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "description": violation['description'],
                "image_path": violation.get('image_path', '')
            }
            
            self.alerts_history.append(alert_data)
            
            with open(self.alert_log_file, 'w', encoding='utf-8') as f:
                json.dump(self.alerts_history, f, ensure_ascii=False, indent=2)
            
        except Exception as e:
            print(f"❌ 警报日志保存失败: {e}")
    
    def publish_alerts(self, violations):
        """发布警报信息"""
        try:
            current_time = time.time()
            
            for violation in violations:
                violation_type = violation['type']
                
                should_alert = False
                
                if violation_type == 'smoking':
                    if current_time - self.last_smoking_alert_time >= self.smoking_cooldown:
                        should_alert = True
                        self.last_smoking_alert_time = current_time
                elif violation_type == 'no_helmet':
                    if current_time - self.last_helmet_alert_time >= self.helmet_cooldown:
                        should_alert = True
                        self.last_helmet_alert_time = current_time
                else:
                    should_alert = True
                
                if not should_alert:
                    print(f"⏰ 冷却时间内，跳过 {violation_type} 警报")
                    continue
                
                print(f"🚨 发布警报: {violation_type} (置信度: {violation['confidence']:.3f})")
                self.save_alert_to_log(violation)
                
        except Exception as e:
            print(f"❌ 警报发布失败: {e}")
    
    def process_frame(self, frame):
        """处理图像帧"""
        if frame is None:
            return
        
        self.frame_count += 1
        current_time = time.time()
        
        # 计算FPS
        if self.frame_count % 30 == 0:
            elapsed = current_time - self.last_frame_time
            self.fps = 30 / elapsed if elapsed > 0 else 0
            self.last_frame_time = current_time
        
        try:
            # 检测违规行为
            violations = self.detect_violations(frame)
            
            # 保存违规截图
            for violation in violations:
                screenshot_path = self.save_violation_screenshot(frame, violation['type'])
                if screenshot_path:
                    violation['image_path'] = screenshot_path
                else:
                    violation['image_path'] = ''
            
            # 在画面上绘制检测结果
            display_frame = frame.copy()
            display_frame = self.draw_detections(display_frame, violations)
            
            # 添加系统信息
            cv2.putText(display_frame, f"Frame: {self.frame_count}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(display_frame, f"FPS: {self.fps:.1f}", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(display_frame, f"Time: {datetime.now().strftime('%H:%M:%S')}", (10, 90), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(display_frame, f"Violations: {len(violations)}", (10, 120), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # 添加目标跟踪器信息
            tracking_info = self.target_tracker.get_tracking_info()
            tracked_count = tracking_info['total_targets']
            cv2.putText(display_frame, f"Tracked: {tracked_count}", (10, 150), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
            
            # 显示实时画面
            if self.show_display:
                cv2.imshow('Violation Detection System - Live Feed', display_frame)
            
            # 发布警报（过滤重复）
            if violations:
                filtered_violations = []
                for violation in violations:
                    if self.target_tracker.should_publish_alert(violation):
                        filtered_violations.append(violation)
                
                if filtered_violations:
                    self.publish_alerts(filtered_violations)
                    print(f"🎯 过滤后发布 {len(filtered_violations)}/{len(violations)} 个违规警报")
                else:
                    print(f"🔄 跳过 {len(violations)} 个重复违规警报")
            
        except Exception as e:
            print(f"❌ 处理失败: {e}")
    
    def run(self):
        """运行检测系统"""
        if self.cap is None or not self.cap.isOpened():
            print("❌ 相机未初始化")
            return
        
        print("🚀 违规行为检测系统启动")
        print("按 'q' 键退出系统")
        
        try:
            while True:
                ret, frame = self.cap.read()
                
                if not ret:
                    print("⚠️  无法读取相机画面")
                    break
                
                self.process_frame(frame)
                
                # 按 'q' 键退出
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("\n🛑 接收到退出信号")
                    break
                
        except KeyboardInterrupt:
            print("\n🛑 接收到停止信号")
        except Exception as e:
            print(f"❌ 发生错误: {e}")
        finally:
            self.cleanup()
    
    def cleanup(self):
        """清理资源"""
        if self.cap is not None:
            self.cap.release()
        cv2.destroyAllWindows()
        print("✅ 资源已清理")


def parse_args():
    parser = argparse.ArgumentParser(description="违规行为检测识别系统")
    parser.add_argument('--source', type=str, default='6', help='相机源 (0=默认相机, 或视频文件路径)')
    parser.add_argument('--smoking-model', type=str, default='models/smoking_best.pt', help='吸烟检测模型路径')
    parser.add_argument('--helmet-model', type=str, default='models/helmet_best.pt', help='头盔检测模型路径')
    parser.add_argument('--smoking-conf', type=float, default=0.5, help='吸烟检测置信度阈值')
    parser.add_argument('--helmet-conf', type=float, default=0.3, help='头盔检测置信度阈值')
    parser.add_argument('--target-timeout', type=float, default=20.0, help='目标消失超时时间（秒）')
    parser.add_argument('--no-display', action='store_true', help='禁用实时画面显示')
    
    args = parser.parse_args()
    return args


def main():
    args = parse_args()
    
    system = None
    try:
        system = ViolationDetectionSystem(args)
        system.run()
    except Exception as e:
        print(f"❌ 系统错误: {e}")
    finally:
        if system is not None:
            system.cleanup()


if __name__ == '__main__':
    main()
