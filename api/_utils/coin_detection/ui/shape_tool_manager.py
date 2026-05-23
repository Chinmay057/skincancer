"""
Shape Tool Manager - Manages active shape tool and switching
Provides unified interface for the main application
"""

import cv2
from ui.rectangle_tool import RectangleTool
from ui.ellipse_tool import EllipseTool
from ui.polygon_tool import PolygonTool
from ui.freehand_tool import FreehandTool
from ui.magnetic_lasso_tool import MagneticLassoTool


class ShapeToolManager:
    """Manages shape tools and provides unified interface"""
    
    # Tool types
    TOOL_RECTANGLE = "rectangle"
    TOOL_ELLIPSE = "ellipse"
    TOOL_POLYGON = "polygon"
    TOOL_FREEHAND = "freehand"
    TOOL_MAGNETIC_LASSO = "magnetic_lasso"
    
    def __init__(self, image, default_tool=None):
        """
        Initialize shape tool manager
        
        Args:
            image: Captured image to annotate
            default_tool: Default tool to activate (defaults to magnetic lasso)
        """
        self.image = image
        self.tools = {}
        self.active_tool_type = None
        self.active_tool = None
        
        # Initialize all tools
        self._initialize_tools()
        
        # Set default tool
        if default_tool is None:
            default_tool = self.TOOL_MAGNETIC_LASSO
        
        self.set_active_tool(default_tool)
    
    def _initialize_tools(self):
        """Initialize all available tools"""
        self.tools[self.TOOL_RECTANGLE] = RectangleTool(self.image)
        self.tools[self.TOOL_ELLIPSE] = EllipseTool(self.image)
        self.tools[self.TOOL_POLYGON] = PolygonTool(self.image)
        self.tools[self.TOOL_FREEHAND] = FreehandTool(self.image)
        self.tools[self.TOOL_MAGNETIC_LASSO] = MagneticLassoTool(self.image)
    
    def set_active_tool(self, tool_type):
        """
        Set the active tool
        
        Args:
            tool_type: Tool type constant (e.g., TOOL_RECTANGLE)
            
        Returns:
            bool: True if tool was set successfully
        """
        if tool_type not in self.tools:
            return False
        
        # Reset previous tool if switching
        if self.active_tool and self.active_tool_type != tool_type:
            self.active_tool.reset()
        
        self.active_tool_type = tool_type
        self.active_tool = self.tools[tool_type]
        
        return True
    
    def get_active_tool_type(self):
        """
        Get the active tool type
        
        Returns:
            str: Active tool type
        """
        return self.active_tool_type
    
    def get_active_tool_name(self):
        """
        Get the active tool name
        
        Returns:
            str: Active tool name
        """
        if self.active_tool:
            return self.active_tool.get_tool_name()
        return "None"
    
    def handle_mouse_down(self, x, y):
        """
        Handle mouse button down event
        
        Args:
            x, y: Mouse position
        """
        if self.active_tool:
            # For freehand and rectangle/ellipse, start drawing
            if self.active_tool_type in [self.TOOL_FREEHAND, self.TOOL_RECTANGLE, self.TOOL_ELLIPSE]:
                self.active_tool.add_point(x, y)
            # For polygon and lasso, add point
            elif self.active_tool_type in [self.TOOL_POLYGON, self.TOOL_MAGNETIC_LASSO]:
                self.active_tool.add_point(x, y)
    
    def handle_mouse_up(self, x, y):
        """
        Handle mouse button up event
        
        Args:
            x, y: Mouse position
        """
        if self.active_tool:
            # For freehand, finish drawing
            if self.active_tool_type == self.TOOL_FREEHAND:
                if self.active_tool.is_drawing:
                    self.active_tool.add_point(x, y)  # Finalize
            # For rectangle/ellipse, finish drawing
            elif self.active_tool_type in [self.TOOL_RECTANGLE, self.TOOL_ELLIPSE]:
                if self.active_tool.is_drawing:
                    self.active_tool.add_point(x, y)  # Finalize
    
    def handle_mouse_move(self, x, y):
        """
        Handle mouse move event
        
        Args:
            x, y: Mouse position
        """
        if self.active_tool:
            self.active_tool.update_preview(x, y)
    
    def undo_last_action(self):
        """
        Undo last action (tool-specific)
        
        Returns:
            bool: True if undo was successful
        """
        if self.active_tool:
            # Polygon and lasso support undo
            if self.active_tool_type == self.TOOL_POLYGON:
                return self.active_tool.undo_last_vertex()
            elif self.active_tool_type == self.TOOL_MAGNETIC_LASSO:
                return self.active_tool.undo_last_point()
        return False
    
    def reset_active_tool(self):
        """Reset the active tool"""
        if self.active_tool:
            self.active_tool.reset()
    
    def is_shape_complete(self):
        """
        Check if current shape is complete
        
        Returns:
            bool: True if shape is finalized
        """
        if self.active_tool:
            return self.active_tool.is_complete()
        return False
    
    def get_mask(self):
        """
        Get mask from active tool
        
        Returns:
            numpy.ndarray: Binary mask or None
        """
        if self.active_tool:
            return self.active_tool.get_mask()
        return None
    
    def get_state(self):
        """
        Get state of active tool
        
        Returns:
            dict: State information
        """
        if self.active_tool:
            state = self.active_tool.get_state()
            state["active_tool_type"] = self.active_tool_type
            return state
        return {
            "active_tool_type": None,
            "tool_name": "None"
        }
    
    def draw_preview(self, frame):
        """
        Draw preview of active tool
        
        Args:
            frame: Frame to draw on
        """
        if self.active_tool:
            self.active_tool.draw_preview(frame)
    
    def get_tool_list(self):
        """
        Get list of available tools
        
        Returns:
            list: List of (tool_type, tool_name) tuples
        """
        return [
            (self.TOOL_RECTANGLE, "Rectangle"),
            (self.TOOL_ELLIPSE, "Ellipse"),
            (self.TOOL_POLYGON, "Polygon"),
            (self.TOOL_FREEHAND, "Freehand"),
            (self.TOOL_MAGNETIC_LASSO, "Magnetic Lasso")
        ]
