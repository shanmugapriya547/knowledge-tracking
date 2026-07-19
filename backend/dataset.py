import pandas as pd
import numpy as np
import torch
from torch.utils.data import Dataset, DataLoader

class StudentDataset(Dataset):
    def __init__(self, df, max_seq_len=50):
        super().__init__()
        self.max_seq_len = max_seq_len
        self.num_skills = df['skill_id'].max() + 1
        
        # Group by student to create sequences
        self.students = df.groupby('student_id')
        self.student_ids = list(self.students.groups.keys())
        
    def __len__(self):
        return len(self.student_ids)
        
    def __getitem__(self, idx):
        student_id = self.student_ids[idx]
        group = self.students.get_group(student_id).sort_values('timestamp')
        
        # Extract features
        skill_ids = group['skill_id'].values
        corrects = group['correct'].values
        attendance = group['attendance_rate'].values / 100.0 # Normalize
        study_time = group['study_time_mins'].values / 120.0 # Normalize
        difficulties = group['difficulty'].values / 5.0 # Normalize
        
        seq_len = len(skill_ids)
        
        # Pad sequences if they are shorter than max_seq_len, or truncate if longer
        if seq_len > self.max_seq_len:
            skill_ids = skill_ids[-self.max_seq_len:]
            corrects = corrects[-self.max_seq_len:]
            attendance = attendance[-self.max_seq_len:]
            study_time = study_time[-self.max_seq_len:]
            difficulties = difficulties[-self.max_seq_len:]
            seq_len = self.max_seq_len
            
        # Combine into an input block for the model
        # We need to predict 'corrects[t]' using inputs from 0 to t-1
        # Input features at time t: previous skill, previous correct, current skill
        
        # Let's formulate inputs as (skill_current, skill_previous, correct_previous, freq features...)
        # Since this is an auto-regressive task, we define:
        # X: Features at time t that lead to prediction at time t
        # y: Target `correct` at time t
        
        # To make it simple, at time t: we know the skill being tested, the attendance, the study time.
        # We process it through an LSTM. But wait, standard DKT takes x_t = skill_id + correct * num_skills,
        # but since we have extra features, we'll embed skill_id, and concat with the other continuous features.
        
        x_skill = np.zeros(self.max_seq_len, dtype=np.int64)
        x_correct = np.zeros(self.max_seq_len, dtype=np.float32)
        x_attendance = np.zeros(self.max_seq_len, dtype=np.float32)
        x_study = np.zeros(self.max_seq_len, dtype=np.float32)
        x_diff = np.zeros(self.max_seq_len, dtype=np.float32)
        
        target = np.zeros(self.max_seq_len, dtype=np.float32)
        mask = np.zeros(self.max_seq_len, dtype=np.float32)
        
        # Fill data
        x_skill[:seq_len] = skill_ids
        x_correct[:seq_len] = corrects # Though normally we shift, let's just make sure the LSTM doesn't cheat by passing it directly
        
        # Note: If x_correct has the target, the model will just learn identity. 
        # Standard DKT shifts x by 1.
        # x_t = {skill_t, correct_{t-1}, ...}
        
        x_correct_shifted = np.concatenate([[0], corrects[:-1]]) # Default to 0 for first answer
        x_correct[:seq_len] = x_correct_shifted
        
        x_attendance[:seq_len] = attendance
        x_study[:seq_len] = study_time
        x_diff[:seq_len] = difficulties
        
        target[:seq_len] = corrects
        mask[:seq_len] = 1.0 # indicating real data vs padding
        
        inputs = np.stack([x_correct, x_attendance, x_study, x_diff], axis=1) # (max_seq_len, 4)
        
        return (torch.tensor(x_skill, dtype=torch.long), 
                torch.tensor(inputs, dtype=torch.float32), 
                torch.tensor(target, dtype=torch.float32), 
                torch.tensor(mask, dtype=torch.float32))

def create_dataloaders(df_path, batch_size=32):
    df = pd.read_csv(df_path)
    
    # Split by student_id
    student_ids = df['student_id'].unique()
    np.random.shuffle(student_ids)
    
    split_idx = int(0.8 * len(student_ids))
    train_ids = student_ids[:split_idx]
    test_ids = student_ids[split_idx:]
    
    train_df = df[df['student_id'].isin(train_ids)]
    test_df = df[df['student_id'].isin(test_ids)]
    
    train_dataset = StudentDataset(train_df)
    test_dataset = StudentDataset(test_df)
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False)
    
    num_skills = df['skill_id'].max() + 1
    
    return train_loader, test_loader, num_skills
