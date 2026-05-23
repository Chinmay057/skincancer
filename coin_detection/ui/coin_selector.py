"""
Coin Selector UI - Pre-capture modal for selecting reference coin
Displays coin options with images and returns selected coin data
"""

import cv2
import numpy as np
import os
from config import COIN_DATABASE


class CoinSelector:
    def __init__(self):
        self.window_name = "Select Reference Coin"
        self.selected_coin = None
        self.window_width = 700
        self.window_height = 550
        
        # Coin image paths
        self.coin_images = {
            "₹1": "assets/coin_1.png",
            "₹2": "assets/coin_2.png",
            "₹5": "assets/coin_5.png",
            "₹10": "assets/coin_10.png"
        }
        
        # Load coin images
        self.loaded_images = {}
        for coin_name, img_path in self.coin_images.items():
            if os.path.exists(img_path):
                img = cv2.imread(img_path)
                if img is not None:
                    # Resize to 80x80 for display
                    img = cv2.resize(img, (80, 80))
                    self.loaded_images[coin_name] = img
        
    def show_selector(self):
        """
        Display coin selection menu and wait for user selection
        
        Returns:
            dict: Selected coin data with 'name' and 'diameter_mm'
        """
        # Create a blank image for the menu
        menu_img = np.ones((self.window_height, self.window_width, 3), dtype=np.uint8) * 245
        
        # Title
        title = "Select Reference Coin"
        cv2.putText(menu_img, title, (180, 50), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 0, 0), 2)
        
        # Instructions
        instruction = "Click on a coin to select it"
        cv2.putText(menu_img, instruction, (200, 90), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 100, 100), 1)
        
        # Draw coin cards
        start_y = 140
        row_height = 90
        
        # Store button regions for click detection
        self.coin_buttons = {}
        
        # Draw each coin option as a card
        for idx, (coin_name, coin_data) in enumerate(COIN_DATABASE.items()):
            y_pos = start_y + (idx * row_height)
            
            # Card background
            card_x = 50
            card_y = y_pos
            card_w = 600
            card_h = 80
            
            self.coin_buttons[coin_name] = (card_x, card_y, card_w, card_h)
            
            # Draw card
            cv2.rectangle(menu_img, 
                         (card_x, card_y), 
                         (card_x + card_w, card_y + card_h),
                         (255, 255, 255), -1)
            cv2.rectangle(menu_img, 
                         (card_x, card_y), 
                         (card_x + card_w, card_y + card_h),
                         (180, 180, 180), 2)
            
            # Draw coin image if available
            if coin_name in self.loaded_images:
                coin_img = self.loaded_images[coin_name]
                img_x = card_x + 10
                img_y = card_y + (card_h - 80) // 2
                
                # Place coin image on card
                try:
                    menu_img[img_y:img_y+80, img_x:img_x+80] = coin_img
                except:
                    pass  # Skip if image doesn't fit
            
            # Coin name (larger, bold)
            text_x = card_x + 110
            text_y = card_y + 35
            cv2.putText(menu_img, coin_name, (text_x, text_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 0), 2)
            
            # Diameter info
            diameter_text = f"Diameter: {coin_data['diameter_mm']} mm"
            cv2.putText(menu_img, diameter_text, (text_x, text_y + 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (80, 80, 80), 1)
        
        # Store the base image
        self.base_img = menu_img.copy()
        
        # Set up mouse callback
        cv2.namedWindow(self.window_name)
        cv2.setMouseCallback(self.window_name, self._mouse_callback)
        
        # Display and wait for selection
        while self.selected_coin is None:
            cv2.imshow(self.window_name, menu_img)
            key = cv2.waitKey(1) & 0xFF
            
            # Allow ESC to exit
            if key == 27:  # ESC
                cv2.destroyWindow(self.window_name)
                return None
        
        cv2.destroyWindow(self.window_name)
        
        # Return selected coin data
        return {
            "name": self.selected_coin,
            "diameter_mm": COIN_DATABASE[self.selected_coin]["diameter_mm"]
        }
    
    def _mouse_callback(self, event, x, y, flags, param):
        """Handle mouse events for coin selection"""
        if event == cv2.EVENT_LBUTTONDOWN:
            # Check if click is on any coin button
            for coin_name, (bx, by, bw, bh) in self.coin_buttons.items():
                if bx <= x <= bx + bw and by <= y <= by + bh:
                    self.selected_coin = coin_name
                    return
        
        elif event == cv2.EVENT_MOUSEMOVE:
            # Create hover effect
            hover_img = self.base_img.copy()
            
            for coin_name, (bx, by, bw, bh) in self.coin_buttons.items():
                if bx <= x <= bx + bw and by <= y <= by + bh:
                    # Highlight hovered card with light blue
                    cv2.rectangle(hover_img, (bx, by), (bx + bw, by + bh),
                                (255, 240, 200), -1)
                    cv2.rectangle(hover_img, (bx, by), (bx + bw, by + bh),
                                (100, 150, 255), 3)
                    
                    # Redraw coin image
                    if coin_name in self.loaded_images:
                        coin_img = self.loaded_images[coin_name]
                        img_x = bx + 10
                        img_y = by + (bh - 80) // 2
                        try:
                            hover_img[img_y:img_y+80, img_x:img_x+80] = coin_img
                        except:
                            pass
                    
                    # Redraw text
                    coin_data = COIN_DATABASE[coin_name]
                    text_x = bx + 110
                    text_y = by + 35
                    cv2.putText(hover_img, coin_name, (text_x, text_y), 
                               cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 0), 2)
                    diameter_text = f"Diameter: {coin_data['diameter_mm']} mm"
                    cv2.putText(hover_img, diameter_text, (text_x, text_y + 30), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (80, 80, 80), 1)
            
            cv2.imshow(self.window_name, hover_img)


def select_coin():
    """
    Convenience function to show coin selector
    
    Returns:
        dict: Selected coin data or None if cancelled
    """
    selector = CoinSelector()
    return selector.show_selector()
