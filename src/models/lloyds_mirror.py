import numpy as np
import matplotlib.pyplot as plt
from typing import Union, List, Optional

class LloydsMirror:
    def __init__(self, r: Union[float, List[float], np.ndarray], 
        sd: float, 
        rd: Union[float, List[float], np.ndarray], 
        c: float, 
        f_center_array: Union[float, List[float], np.ndarray]):
        """
        Constructor to initialize the properties
        
        Parameters:
        r: Horizontal range (meters), scalar or vector
        sd: Source elevation (meters), negative below sea level
        rd: Receiver elevation(s) (meters), negative below sea level, scalar or vector  
        c: Sound speed (m/s)
        f_center_array: Array of center frequencies (Hz)
        
        Note: Elevation convention - negative values are below sea level (0 = surface)
        """
        self.r = np.asarray(r)
        self.sd = sd
        self.rd = np.asarray(rd)
        self.c = c
        self.f_center_array = np.asarray(f_center_array)
        self.pl = None  
        
    def compute_propagation_loss(self) -> None:
        """Compute the propagation loss over third-octave bands"""
        
        # Create grids for ranges and receiver depths
        Gr, Grd = np.meshgrid(self.r, self.rd)
        
        # Preallocate the output array for propagation loss
        self.pl = np.zeros((len(self.rd), len(self.r), len(self.f_center_array)))
        
        # Loop over each center frequency
        for idx_fc, f_center in enumerate(self.f_center_array):
            f_lower = f_center * 2**(-1/6)
            f_upper = f_center * 2**(1/6)
            
            N = 50
            
            f_band = np.linspace(f_lower, f_upper, N)
            
            pl_linear_sum = np.zeros_like(Gr)
            
            for f in f_band:
                k = 2 * np.pi * f / self.c
                r1 = np.sqrt(Gr**2 + (Grd - self.sd)**2)
                r2 = np.sqrt(Gr**2 + (Grd + self.sd)**2)
                
                # Compute linear pressure (absolute value)
                p = np.abs(np.exp(-1j * k * r1) / r1 - np.exp(-1j * k * r2) / r2)
                
                # Accumulate squared pressure (power)
                pl_linear_sum = pl_linear_sum + p**2
                
            # Average power over the band and convert to dB
            pl_average_linear = np.sqrt(pl_linear_sum / len(f_band))
            self.pl[:, :, idx_fc] = 20 * np.log10(pl_average_linear)
        
    def plot_propagation_loss(self, receiver_depth_index: int = 0, 
                            center_frequency_index: int = 0) -> None:
        """
        Plot PL using imshow or line plots when appropriate
        
        Parameters:
        receiver_depth_index: Index of the receiver depth to plot (for 1D plots)
        center_frequency_index: Index of the center frequency to plot (for 2D plots)
        """
        if self.pl is None:
            raise ValueError('Propagation loss has not been computed. Call compute_propagation_loss() first.')
            
        num_rd = len(self.rd)
        num_fc = len(self.f_center_array)
        
        can_plot_2d = num_rd > 1 and len(self.r) > 1

        if can_plot_2d:
            # Plot a 2D image using imshow
            plt.figure(figsize=(10, 8))
            pl_data = self.pl[:, :, center_frequency_index]
            im = plt.imshow(pl_data,
                          extent=[self.r.min(), self.r.max(), self.rd.max(), self.rd.min()],
                          aspect='auto',
                          cmap='jet')
            plt.gca().invert_yaxis()
            plt.colorbar(im, label='Propagation Loss (dB)')
            plt.xlabel('Range (m)')
            plt.ylabel('Receiver Depth (m)')
            plt.title(f'Propagation Loss at f = {self.f_center_array[center_frequency_index]:.1f} Hz')
        else:
            # Plot a 1D line plot
            plt.figure(figsize=(10, 6))
            for idx_fc in range(num_fc):
                plt.plot(self.r, self.pl[receiver_depth_index, :, idx_fc],
                        label=f'{self.f_center_array[idx_fc]:.1f} Hz')
            plt.xlabel('Range (m)')
            plt.ylabel('Propagation Loss (dB)')
            plt.title(f'Propagation Loss vs. Range at rd = {self.rd[receiver_depth_index]:.1f} m')
            plt.legend()
            plt.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.show()

    def get_propagation_loss(self) -> np.ndarray:
        """
        Get the computed propagation loss array
        
        Returns:
        np.ndarray: Propagation loss array with shape (num_receiver_depths, num_ranges, num_frequencies)
        """
        if self.pl is None:
            raise ValueError('Propagation loss has not been computed. Call compute_propagation_loss() first.')
        return self.pl

    def plot_multiple_frequencies_2d(self, max_frequencies: int = 4) -> None:
        """
        Plot multiple frequencies as 2D subplots
        
        Parameters:
        max_frequencies: Maximum number of frequencies to plot
        """
        if self.pl is None:
            raise ValueError('Propagation loss has not been computed. Call compute_propagation_loss() first.')
            
        num_fc = len(self.f_center_array)
        num_plots = min(max_frequencies, num_fc)
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        axes = axes.flatten()
        
        for i in range(num_plots):
            pl_data = self.pl[:, :, i]
            im = axes[i].imshow(pl_data,
                              extent=[self.r.min(), self.r.max(), self.rd.max(), self.rd.min()],
                              aspect='auto',
                              cmap='jet')
            axes[i].invert_yaxis()
            axes[i].set_xlabel('Range (m)')
            axes[i].set_ylabel('Receiver Depth (m)')
            axes[i].set_title(f'f = {self.f_center_array[i]:.1f} Hz')
            plt.colorbar(im, ax=axes[i], label='Propagation Loss (dB)')
        
        # Hide unused subplots
        for i in range(num_plots, len(axes)):
            axes[i].set_visible(False)
            
        plt.tight_layout()
        plt.show()
        
        
    def create_visualization_data(self):
        if self.pl is None:
            return None
        
        # Return the 2D propagation loss data
        return {
            'data': self.pl[:, :, 0],  # First frequency slice
            'r_range': [self.r.min(), self.r.max()],
            'rd_range': [self.rd.min(), self.rd.max()],
            'frequency': self.f_center_array[0]
        }