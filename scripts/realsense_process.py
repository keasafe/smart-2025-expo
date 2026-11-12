import pyrealsense2 as rs
import numpy as np
import time
import cv2
import random
from yoloframework import *
from marker import *
class RealsenseCamera():
    def __init__(self,resultQ):
        self.resultQ=resultQ
        ############ REALSENSE#####
        # Configure depth and color streams
        print("Loading Intel Realsense Camera")
        self.makernode = MarkerPublisher()
        self.pipeline = rs.pipeline()
        config = rs.config()
        config.enable_stream(rs.stream.color, 1280, 720, rs.format.bgr8, 15)
        config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 15)
        # Start streaming
        self.pipeline.start(config)
        align_to = rs.stream.color
        self.align = rs.align(align_to)
        self.images = None
        self.color_image = None
        self.depth_image=None
        self.yolo_model = YOLOframework("yolo11n.pt")
        # Assign random color to each class
        self.yolo_classes = list(self.yolo_model.model.names.values())
        self.classes_ids = [self.yolo_classes.index(clas) for clas in self.yolo_classes]
        self.colors = {cls_id: random.choices(range(256), k=3) for cls_id in self.classes_ids}
        self.once= True
        self.work()
        
    def work(self):
        while True:
            try:
                frames = self.pipeline.wait_for_frames()
                aligned_frames = self.align.process(frames)
                depth_frame = aligned_frames.get_depth_frame()
                color_frame = aligned_frames.get_color_frame()

                self.depth_image = np.asanyarray(depth_frame.get_data())
                self.color_image = np.asanyarray(color_frame.get_data())
                results= self.yolo_model.Detect(self.color_image)
                object_img, object_dict = self.yolo_model.ResulteDissembly(self.color_image,results)
                depth_intrin = depth_frame.profile.as_video_stream_profile().intrinsics
                object_pos_dict = {}
                pos_text = ""
                x =0
                y =0
                d_z =0
                x_offset=0.2/1000.0
                y_offset=140.35/1000.0
                z_offset=1045/1000.0
                if len(object_dict):
                    for class_name in object_dict:
                        x=object_dict[class_name][0]
                        y=object_dict[class_name][1]
                        depth= depth_frame.get_distance(x,y) # depth 값을 얻는 과정
                        d_point = rs.rs2_deproject_pixel_to_point(depth_intrin, [x,y], depth)
                        _d_x,_d_y,_d_z=d_point
                        d_x = _d_x*100
                        d_y = _d_y*100  
                        d_z = round(_d_z*100,1)
                        pos_text= "X:"+str(x)+", Y:"+str(y)+", Z:"+str(d_z)
                        #object_img = cv2.putText(object_img, pos_text,(x-100,y-20),0,1,(255,0,255),2)

                        if x > 0 and y > 0 and d_z >0:
                            # maker_x= -(x/1000.0 )
                            # maker_y=-(d_z/100.0 )
                            # maker_z= -(y/1000.0 )
                            maker_x= ((-d_x/100.0) - (x_offset))
                            maker_y= ((-d_z/100.0) + (y_offset))
                            maker_z= ((-d_y/100.0) + (z_offset))
                            # maker_x= -((x/1000.0) - (x_offset))
                            # maker_y=-((d_z/100.0) - y_offset)
                            # maker_z= -(y/1000.0 - z_offset)
                            object_pos_dict[class_name]=[round(maker_x,1),round(maker_y,1),round(maker_z,1)]
                            self.makernode.create_maker(maker_x, maker_y, maker_z)
                        #     self.iksolvenode.move_to_pose(x, d_z, y)
                        #     self.once = True
                else :
                    pass

                self.resultQ.put((object_img, object_pos_dict))

            except Exception  as e:
                print("realsense ERR :", e)

    def release(self):
        self.pipeline.stop()
