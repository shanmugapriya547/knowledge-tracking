import torch
import torch.nn as nn
import torch.optim as optim
import os
from dataset import create_dataloaders
from model_dkt import DKTModel
import time

def train_model(data_path="student_data.csv", model_path="dkt_model.pth", epochs=20, batch_size=32):
    print(f"Loading data from {data_path}...")
    train_loader, test_loader, num_skills = create_dataloaders(data_path, batch_size)
    print(f"Num skills found: {num_skills}")
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    model = DKTModel(num_skills=num_skills).to(device)
    optimizer = optim.Adam(model.parameters(), lr=0.005)
    
    # Binary Cross Entropy loss, since we predict probability of correct answer
    criterion = nn.BCELoss(reduction='none') 
    
    best_loss = float('inf')
    
    for epoch in range(epochs):
        model.train()
        train_loss = 0.0
        total_steps = 0
        
        for batch in train_loader:
            skills, features, targets, mask = [b.to(device) for b in batch]
            
            optimizer.zero_grad()
            
            outputs = model(skills, features) # (batch, seq_len)
            
            # Compute loss, apply mask for padded elements
            loss = criterion(outputs, targets)
            loss = (loss * mask).sum() / mask.sum()
            
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item()
            total_steps += 1
            
        avg_train_loss = train_loss / total_steps
        
        # Validation
        model.eval()
        val_loss = 0.0
        val_steps = 0
        correct_preds = 0
        total_preds = 0
        
        with torch.no_grad():
            for batch in test_loader:
                skills, features, targets, mask = [b.to(device) for b in batch]
                outputs = model(skills, features) # Probabilities
                
                loss = criterion(outputs, targets)
                loss = (loss * mask).sum() / mask.sum()
                val_loss += loss.item()
                val_steps += 1
                
                # Accuracy computation
                preds = (outputs > 0.5).float()
                correct_preds += ((preds == targets) * mask).sum().item()
                total_preds += mask.sum().item()
                
        avg_val_loss = val_loss / val_steps
        accuracy = correct_preds / max(1, total_preds)
        
        print(f"Epoch {epoch+1}/{epochs} - Train Loss: {avg_train_loss:.4f} - Val Loss: {avg_val_loss:.4f} - Val Acc: {accuracy:.4f}")
        
        if avg_val_loss < best_loss:
            best_loss = avg_val_loss
            torch.save({
                'model_state_dict': model.state_dict(),
                'num_skills': num_skills
            }, model_path)
            
    print(f"Training complete. Best model saved to {model_path}.")

if __name__ == "__main__":
    start_time = time.time()
    train_model(epochs=15, batch_size=16)
    print(f"Finished in {time.time() - start_time:.2f} seconds.")
