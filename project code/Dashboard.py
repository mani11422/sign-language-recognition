__author__ = 'Mohsin Raza , Muhammad Awais Sarwar'

from PyQt5 import QtWidgets, uic
from PyQt5.QtWidgets import QMessageBox
from PyQt5.QtCore import QUrl
from PyQt5.QtGui import QImage
from PyQt5.QtGui import QPixmap
from PyQt5 import QtCore						#importing pyqt5 libraries
from PyQt5.QtCore import QTimer,Qt 
from PyQt5 import QtGui							
from tkinter import filedialog					#for file export module
from tkinter import * 
import tkinter as tk
from matplotlib import pyplot as plt 			#for gesture viewer
from matplotlib.widgets import Button
import sys										#for pyqt
import os										#for removal of files
import cv2										#for the camera operations
import numpy as np 								#proceesing on images
import qimage2ndarray 							#convers images into matrix
import win32api
import winGuiAuto			
import win32gui
import win32con									#for removing title cv2 window and always on top
import keyboard									#for pressing keys
import pyttsx3									#for tts assistance
import shutil									#for removal of directories
index = 0										#index used for gesture viewer
engine = pyttsx3.init()							#engine initialization for audio tts assistance

def nothing(x):
	pass

image_x, image_y = 64,64						#image resolution

classifier = None
try:
	try:
		from tensorflow.keras.models import load_model
	except Exception:
		from keras.models import load_model
	if os.path.exists('ASLModel.h5'):
		classifier = load_model('ASLModel.h5')
except Exception as e:
	print("Warning: ASLModel.h5 could not be loaded:", e)

def setupSampleGestures():
	sample_dir = "SampleGestures"
	dataset_dir = os.path.join("Dataset", "test_set")
	if not os.path.exists(sample_dir):
		os.makedirs(sample_dir)
	if os.path.exists(dataset_dir):
		for folder in os.listdir(dataset_dir):
			folder_path = os.path.join(dataset_dir, folder)
			if os.path.isdir(folder_path):
				target_file = os.path.join(sample_dir, f"{folder}.png")
				if not os.path.exists(target_file):
					for img_name in os.listdir(folder_path):
						if img_name.endswith(".png"):
							src = os.path.join(folder_path, img_name)
							shutil.copy(src, target_file)
							break

setupSampleGestures()

def fileSearch():
	"""Searches each file ending with .png in SampleGestures directory so that custom/sample gestures can be passed to predictor() function"""
	setupSampleGestures()
	fileEntry=[]
	if os.path.exists("SampleGestures"):
		for file in os.listdir("SampleGestures"):
			if file.endswith(".png") and not file.startswith("."):
				fileEntry.append(file)
	return fileEntry							

def load_images_from_folder(folder):
    """Searches each images in a specified directory"""
    images = []
    if os.path.exists(folder):
        for filename in os.listdir(folder):
            img = cv2.imread(os.path.join(folder,filename))
            if img is not None:
                images.append(img)
    return images

def toggle_imagesfwd(event):
	"""displays next images act as a gesutre viewer"""
	img=load_images_from_folder('TempGest/')
	global index

	index += 1

	try:
		if index < len(img):
			plt.axes()
			plt.imshow(img[index])
			plt.draw()
	except:
		pass

def toggle_imagesrev(event):
	"""displays previous images act as a gesutre viewer"""
	img=load_images_from_folder('TempGest/')
	global index

	index -= 1

	try:
		if index < len(img) and index>=0:
			plt.axes()
			plt.imshow(img[index])
			plt.draw()
	except:
		pass

def openimg():
	"""displays predefined gesture images at right most window"""
	cv2.namedWindow("Image", cv2.WINDOW_NORMAL )
	image = cv2.imread('template.png')
	if image is not None:
		cv2.imshow("Image",image)
		cv2.setWindowProperty("Image",cv2.WND_PROP_FULLSCREEN,cv2.WINDOW_FULLSCREEN)
		cv2.resizeWindow("Image",298,430)
		cv2.moveWindow("Image", 1052,214)


def removeFile():
	"""Removes the temp.txt and tempgest directory if any stop button is pressed oor application is closed"""
	try:
		os.remove("temp.txt")
	except:
		pass
	try:
		shutil.rmtree("TempGest")
	except:
		pass

def clearfunc(cam):
	"""shut downs the opened camera and calls removeFile() Func"""
	if cam is not None:
		cam.release()
	cv2.destroyAllWindows()
	removeFile()

def clearfunc2(cam):
	"""shut downs the opened camera"""
	if cam is not None:
		cam.release()
	cv2.destroyAllWindows()

def saveBuff(self,cam,finalBuffer):
	"""Save the file as temp.txt if save button is pressed in sentence formation through gui"""
	if cam is not None:
		cam.release()
	cv2.destroyAllWindows()
	if(len(finalBuffer)>=1):
		f=open("temp.txt","w")
		for i in finalBuffer:
			f.write(i)
		f.close()


def capture_images(self,cam,saveimg,mask):
	"""Saves the images for custom gestures if button is pressed in custom gesture generationn through gui"""
	if cam is not None:
		cam.release()
	cv2.destroyAllWindows()
	if not os.path.exists('./SampleGestures'):
		os.mkdir('./SampleGestures')

	gesname=saveimg[-1]
	if(len(gesname)>=1):
		img_name = "./SampleGestures/"+"{}.png".format(str(gesname))
		save_img = cv2.resize(mask, (image_x, image_y))
		cv2.imwrite(img_name, save_img)


def controlTimer(self):
	# if timer is stopped
	self.timer.isActive()
	# create video capture
	self.cam = cv2.VideoCapture(0)
	# start timer
	self.timer.start(20)
            

def predictor():
	""" Depending on model loaded and customgesture saved prediction is made by checking array or through OpenCV template matching """
	import numpy as np
	result = None
	if classifier is not None:
		try:
			try:
				from tensorflow.keras.preprocessing import image
			except Exception:
				from keras.preprocessing import image
			test_image = image.load_img('1.png', target_size=(64, 64))
			test_image = image.img_to_array(test_image)
			test_image = test_image.astype('float32') / 255.0  # Normalize 0..255 to 0..1 matching cnn_model.py training!
			test_image = np.expand_dims(test_image, axis = 0)
			result = classifier.predict(test_image, verbose=0)
			if result is not None and len(result) > 0:
				pred_class = np.argmax(result[0])
				confidence = float(result[0][pred_class])
				if confidence > 0.3:
					return chr(ord('A') + int(pred_class))
		except Exception:
			pass

	# High-performance OpenCV Matcher Fallback
	original = cv2.imread("1.png", cv2.IMREAD_GRAYSCALE)
	if original is None:
		return ''

	fileEntry = fileSearch()
	best_match = ''
	best_score = -1.0

	for file_name in fileEntry:
		try:
			sample_path = os.path.join("SampleGestures", file_name)
			sample_img = cv2.imread(sample_path, cv2.IMREAD_GRAYSCALE)
			if sample_img is None:
				continue

			sample_resized = cv2.resize(sample_img, (64, 64))
			orig_resized = cv2.resize(original, (64, 64))

			res = cv2.matchTemplate(orig_resized, sample_resized, cv2.TM_CCOEFF_NORMED)
			score = float(res[0][0])

			if score > best_score:
				best_score = score
				best_match = file_name.replace('.png', '')
		except Exception:
			pass

	if best_score > 0.25 and best_match:
		if best_match == 'sp':
			return ' '
		return best_match

	return ''
			   

def checkFile():
	"""retrieve the content of temp.txt for export module """
	checkfile=os.path.isfile('temp.txt')
	if(checkfile==True):
		fr=open("temp.txt","r")
		content=fr.read()
		fr.close()
	else:
		content="No Content Available"
	return content

class Dashboard(QtWidgets.QMainWindow):
	def __init__(self):
		super(Dashboard, self).__init__()
		self.setWindowFlags(QtCore.Qt.WindowMinimizeButtonHint)
		cap = cv2.VideoCapture('gestfinal2.min.mp4')
		   
		# Read until video is completed 
		while(cap.isOpened()):
			ret, frame = cap.read()
			if ret == True:
		# Capture frame-by-frame 
				ret, frame = cap.read() 
				cv2.namedWindow("mask", cv2.WINDOW_NORMAL)
				cv2.imshow("mask", frame)
				cv2.setWindowProperty("mask",cv2.WND_PROP_FULLSCREEN,cv2.WINDOW_FULLSCREEN)
				cv2.resizeWindow("mask",720,400)
				cv2.moveWindow("mask", 320,220)
				
				if cv2.waitKey(25) & 0xFF == ord('q'):
					break

			else:
				break
		   
		# When everything done, release  
		cap.release() 
		   
		# Closes all the frames 
		cv2.destroyAllWindows()
		self.setWindowIcon(QtGui.QIcon('icons/windowLogo.png'))
		self.title = 'Sign language Recognition'
		uic.loadUi('UI_Files/dash.ui', self)
		self.cam = None
		self.setWindowTitle(self.title)
		self.timer = QTimer()
		self.create.clicked.connect(self.createGest)
		self.exp2.clicked.connect(self.exportFile)
		self.scan_sen.clicked.connect(self.scanSent)
		self.scan_sinlge.clicked.connect(self.scanSingle)
		self.create.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		self.scan_sen.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		self.scan_sinlge.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		self.exp2.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		self.exit_button.clicked.connect(self.quitApplication)
		self._layout = self.layout()
		self.label_3 = QtWidgets.QLabel()
		movie = QtGui.QMovie("icons/dashAnimation.gif")
		self.label_3.setMovie(movie)
		self.label_3.setGeometry(0,160,780,441)
		movie.start()
		self._layout.addWidget(self.label_3)
		self.setObjectName('Message_Window')
		
	def quitApplication(self):
		"""shutsdown the GUI window along with removal of files"""
		userReply = QMessageBox.question(self, 'Quit Application', "Are you sure you want to quit this app?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
		if userReply == QMessageBox.Yes:
			removeFile()
			keyboard.press_and_release('alt+F4')

	def createGest(self):
		""" Custom gesture generation module"""
		if hasattr(self, 'cam') and self.cam is not None:
			try:
				clearfunc(self.cam)
			except Exception:
				pass
		self.cam = cv2.VideoCapture(0)
		gesname=""
		uic.loadUi('UI_Files/create_gest.ui', self)
		self.setWindowTitle(self.title)
		self.create.clicked.connect(self.createGest)
		self.exp2.clicked.connect(self.exportFile)
		self.scan_sen.clicked.connect(self.scanSent)
		self.scan_sinlge.clicked.connect(self.scanSingle)
		self.linkButton.clicked.connect(openimg)
		self.create.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		self.scan_sen.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		self.scan_sinlge.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		self.exp2.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		self.pushButton_2.clicked.connect(lambda:clearfunc(self.cam))
		try:
			self.exit_button.clicked.connect(lambda:clearfunc(self.cam))
		except:
			pass
		self.exit_button.clicked.connect(self.quitApplication)
		self.plainTextEdit.setPlaceholderText("Enter Gesture Name Here") 
		try:
			self.trackbar.setValue(250)
		except Exception:
			pass
		img_text = ''
		saveimg=[]
		while True:
			ret, frame = self.cam.read()
			if not ret or frame is None:
				break
			frame = cv2.flip(frame,1)
			try:
				frame=cv2.resize(frame,(321,270))
				frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
				img2 = cv2.rectangle(frame, (150,50),(300,200), (0,255,0), thickness=2, lineType=8, shift=0)
			except:
				keyboard.press_and_release('esc')

			height2, width2, channel2 = img2.shape
			step2 = channel2 * width2
        	# create QImage from image
			try:
				qImg2 = QImage(img2.data, width2, height2, step2, QImage.Format_RGB888)
				self.label_3.setPixmap(QPixmap.fromImage(qImg2))
				slider2 = self.trackbar.value()
				if slider2 <= 0:
					slider2 = 250
			except:
				slider2 = 250

			lower_blue = np.array([0, 0, 0])
			upper_blue = np.array([179, 255, slider2])
			imcrop = img2[52:198, 152:298]
			hsv = cv2.cvtColor(imcrop, cv2.COLOR_BGR2HSV)
			mask = cv2.inRange(hsv, lower_blue, upper_blue)
			
			cv2.namedWindow("mask", cv2.WINDOW_NORMAL)
			cv2.imshow("mask", mask)
			cv2.resizeWindow("mask", 250, 250)

			hwnd = winGuiAuto.findTopWindow("mask")
			win32gui.SetWindowPos(hwnd, win32con.HWND_TOP, 0,0,0,0,win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_NOACTIVATE)

			try:
				ges_name = self.plainTextEdit.toPlainText()
			except:
				pass
			if(len(ges_name)>=1):
				saveimg.append(ges_name)
			else:
				saveimg.append(ges_name)
				ges_name=''

			try:
				self.pushButton.clicked.connect(lambda:capture_images(self,self.cam,saveimg,mask))
			except:
				pass			
			
			gesname=saveimg[-1]

			if keyboard.is_pressed('shift+s'):
				if not os.path.exists('./SampleGestures'):
					os.mkdir('./SampleGestures')
				if(len(gesname)>=1):
					img_name = "./SampleGestures/"+"{}.png".format(str(gesname))
					save_img = cv2.resize(mask, (image_x, image_y))
					cv2.imwrite(img_name, save_img)
				break

			QtWidgets.QApplication.processEvents()

			if cv2.waitKey(1) == 27:
				break
		
		self.cam.release()
		cv2.destroyAllWindows()

		if os.path.exists("./SampleGestures/"+str(gesname)+".png"):
			QtWidgets.QMessageBox.about(self, "Success", "Gesture Saved Successfully!")

	def exportFile(self):
		"""export file module with tts assistance and gesturre viewer"""
		try:
			clearfunc2(self.cam)
		except:
			pass
		uic.loadUi('UI_Files/export.ui', self)
		self.setWindowTitle(self.title)
		self.create.clicked.connect(self.createGest)
		self.exp2.clicked.connect(self.exportFile)
		self.scan_sen.clicked.connect(self.scanSent)
		self.scan_sinlge.clicked.connect(self.scanSingle)
		self.create.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		self.scan_sen.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		self.scan_sinlge.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		self.exp2.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		self.exit_button.clicked.connect(self.quitApplication)
		content=checkFile()
		self.textBrowser_98.setText("		 "+content)
		engine.say(str(content).lower())
		try:
			engine.runAndWait()
		except:
			pass
		if(content=="File Not Found"):
			self.pushButton_2.setEnabled(False)
			self.pushButton_3.setEnabled(False)
		else:
			self.pushButton_2.clicked.connect(self.on_click)
			try:
				self.pushButton_3.clicked.connect(self.gestureViewer)
			except:
				pass

	def on_click(self):
		"""Opens tkinter window to save file at desired location """
		content=checkFile()
		root=Tk()
		root.withdraw()
		root.filename =  filedialog.asksaveasfilename(initialdir = "/",title = "Select file",filetypes = (("Text files","*.txt"),("all files","*.*")))
		name=root.filename
		#fr.close()
		fw=open(name+".txt","w")
		if(content=='No Content Available'):
			content=" "
		fw.write(content)
		try:
			os.remove("temp.txt")
			shutil.rmtree("TempGest")
		except:
			QtWidgets.QMessageBox.about(self, "Information", "Nothing to export")
		fw.close()
		root.destroy()

		if not os.path.exists('temp.txt'):
			if os.path.exists('.txt'):
				os.remove('.txt')
			else:
				QtWidgets.QMessageBox.about(self, "Information", "File saved successfully!")
				self.textBrowser_98.setText("		 ")
	
	def gestureViewer(self):
		"""gesture viewer through matplotlib """
		try:
			img=load_images_from_folder('TempGest/')
			plt.imshow(img[index])
		except:
			plt.text(0.5, 0.5, 'No new Gesture Available', horizontalalignment='center',verticalalignment='center')
		axcut = plt.axes([0.9, 0.0, 0.1, 0.075])
		axcut1 = plt.axes([0.0, 0.0, 0.1, 0.075])
		bcut = Button(axcut, 'Next', color='dodgerblue', hovercolor='lightgreen')
		bcut1 = Button(axcut1, 'Previous', color='dodgerblue', hovercolor='lightgreen')

		#plt.connect('button_press_event', toggle_imagesfwd)
		bcut.on_clicked(toggle_imagesfwd)
		bcut1.on_clicked(toggle_imagesrev)
		plt.show()
		axcut._button = bcut 		#creating a reference for that element
		axcut1._button1 = bcut1
	#buttonaxe._button = bcut


	def scanSent(self):
		"""sentence formation module """
		if hasattr(self, 'cam') and self.cam is not None:
			try:
				clearfunc(self.cam)
			except Exception:
				pass
		self.cam = cv2.VideoCapture(0)
		uic.loadUi('UI_Files/scan_sent.ui', self)
		self.setWindowTitle(self.title)
		self.create.clicked.connect(self.createGest)
		self.exp2.clicked.connect(self.exportFile)
		self.scan_sen.clicked.connect(self.scanSent)
		self.scan_sinlge.clicked.connect(self.scanSingle)	
		try:
			self.pushButton_2.clicked.connect(lambda:clearfunc(self.cam))
		except:
			pass
		self.linkButton.clicked.connect(openimg)
		self.create.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		self.scan_sen.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		self.scan_sinlge.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		self.exp2.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		try:
			self.exit_button.clicked.connect(lambda:clearfunc(self.cam))
		except:
			pass
		self.exit_button.clicked.connect(self.quitApplication)
		try:
			self.trackbar.setValue(250)
		except Exception:
			pass
		img_text = ''
		append_text=''
		new_text=''
		finalBuffer=[]
		counts=0
		while True:
			ret, frame = self.cam.read()
			if not ret or frame is None:
				break
			frame = cv2.flip(frame,1)
			try:
				frame=cv2.resize(frame,(331,310))
			
			
				frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
				img = cv2.rectangle(frame, (150,50),(300,200), (0,255,0), thickness=2, lineType=8, shift=0)
			except:
				keyboard.press_and_release('esc')
				keyboard.press_and_release('esc')

			height, width, channel = img.shape
			step = channel * width
        	# create QImage from image
			try:
				qImg = QImage(img.data, width, height, step, QImage.Format_RGB888)
				self.label_3.setPixmap(QPixmap.fromImage(qImg))
				slider = self.trackbar.value()
				if slider <= 0:
					slider = 250
			except:
				slider = 250
				
			lower_blue = np.array([0, 0, 0])
			upper_blue = np.array([179, 255, slider])
			imcrop = img[52:198, 152:298]
			hsv = cv2.cvtColor(imcrop, cv2.COLOR_BGR2HSV)
			mask1 = cv2.inRange(hsv, lower_blue, upper_blue)
			
			cv2.namedWindow("mask", cv2.WINDOW_NORMAL)
			cv2.imshow("mask", mask1)
			cv2.resizeWindow("mask", 250, 250)

			hwnd = winGuiAuto.findTopWindow("mask")
			win32gui.SetWindowPos(hwnd, win32con.HWND_TOP, 0,0,0,0,win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_NOACTIVATE)

			try:
				if img_text:
					self.textBrowser.setHtml(f"<div style='text-align:center; font-size:48px; color:#00FF00; font-weight:bold; margin-top:20px;'>{img_text}</div>")
			except:
				pass
			img_name = "1.png"
			save_img = cv2.resize(mask1, (image_x, image_y))
			cv2.imwrite(img_name, save_img)
			img_text=predictor()
			if cv2.waitKey(1) == ord('c'):
					try:
						counts+=1
						append_text+=img_text
						new_text+=img_text
						if not os.path.exists('./TempGest'):
							os.mkdir('./TempGest')
						img_names = "./TempGest/"+"{}{}.png".format(str(counts),str(img_text))
						save_imgs = cv2.resize(mask1, (image_x, image_y))
						cv2.imwrite(img_names, save_imgs)
						self.textBrowser_4.setText(new_text)
					except:
						append_text+=''
					
					if(len(append_text)>1):
						finalBuffer.append(append_text)
						append_text=''
					else:
						finalBuffer.append(append_text)
						append_text=''
					 
			try:
				self.pushButton.clicked.connect(lambda:saveBuff(self,self.cam,finalBuffer))
			except:
				pass

			QtWidgets.QApplication.processEvents()

			if cv2.waitKey(1) == 27:
				break

			if keyboard.is_pressed('shift+s'):
				if(len(finalBuffer)>=1):
					f=open("temp.txt","w")
					for i in finalBuffer:
						f.write(i)
					f.close()
				break

			
		self.cam.release()
		cv2.destroyAllWindows()

		if os.path.exists('temp.txt'):
			QtWidgets.QMessageBox.about(self, "Information", "File is temporarily saved ... you can now proceed to export")
		try:
			self.textBrowser.setText("		 ")
		except:
			pass

	def scanSingle(self):
		"""Single gesture scanner """
		if hasattr(self, 'cam') and self.cam is not None:
			try:
				clearfunc(self.cam)
			except Exception:
				pass
		self.cam = cv2.VideoCapture(0)
		uic.loadUi('UI_Files/scan_single.ui', self)
		self.setWindowTitle(self.title)
		self.create.clicked.connect(self.createGest)
		self.exp2.clicked.connect(self.exportFile)
		self.scan_sen.clicked.connect(self.scanSent)
		self.scan_sinlge.clicked.connect(self.scanSingle)
		self.pushButton_2.clicked.connect(lambda:clearfunc(self.cam))
		self.linkButton.clicked.connect(openimg)
		self.create.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		self.scan_sen.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		self.scan_sinlge.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		self.exp2.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
		try:
			self.exit_button.clicked.connect(lambda:clearfunc(self.cam))
		except:
			pass
		self.exit_button.clicked.connect(self.quitApplication)
		try:
			self.trackbar.setValue(250)
		except Exception:
			pass
		img_text = ''
		while True:
			ret, frame = self.cam.read()
			if not ret or frame is None:
				break
			frame = cv2.flip(frame,1)
			try:
				frame=cv2.resize(frame,(321,270))
				frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
				img1 = cv2.rectangle(frame, (150,50),(300,200), (0,255,0), thickness=2, lineType=8, shift=0)
			except:
				keyboard.press_and_release('esc')

			height1, width1, channel1 = img1.shape
			step1 = channel1 * width1
        	# create QImage from image
			try:
				qImg1 = QImage(img1.data, width1, height1, step1, QImage.Format_RGB888)
				self.label_3.setPixmap(QPixmap.fromImage(qImg1))
				slider1 = self.trackbar.value()
				if slider1 <= 0:
					slider1 = 250
			except:
				slider1 = 250

			lower_blue = np.array([0, 0, 0])
			upper_blue = np.array([179, 255, slider1])
			
			imcrop = img1[52:198, 152:298]
			hsv = cv2.cvtColor(imcrop, cv2.COLOR_BGR2HSV)
			mask = cv2.inRange(hsv, lower_blue, upper_blue)
			
			cv2.namedWindow("mask", cv2.WINDOW_NORMAL)
			cv2.imshow("mask", mask)
			cv2.resizeWindow("mask", 250, 250)

			hwnd = winGuiAuto.findTopWindow("mask")
			win32gui.SetWindowPos(hwnd, win32con.HWND_TOP, 0,0,0,0,win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_NOACTIVATE)
			
			try:
				if img_text:
					self.textBrowser.setHtml(f"<div style='text-align:center; font-size:72px; color:#00FF00; font-weight:bold; padding-top:40px;'>{img_text}</div>")
				else:
					self.textBrowser.setHtml("<div style='text-align:center; font-size:24px; color:#888888; padding-top:80px;'>Scanning...</div>")
			except:
				pass

			img_name = "1.png"
			save_img = cv2.resize(mask, (image_x, image_y))
			cv2.imwrite(img_name, save_img)
			img_text = predictor()

			QtWidgets.QApplication.processEvents()

			if cv2.waitKey(1) == 27:
			    break

		self.cam.release()
		cv2.destroyAllWindows()

app = QtWidgets.QApplication([])
win = Dashboard()
win.show()
sys.exit(app.exec())