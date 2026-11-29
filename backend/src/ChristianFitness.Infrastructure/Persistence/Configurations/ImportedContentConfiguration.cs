using ChristianFitness.Domain.Content;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace ChristianFitness.Infrastructure.Persistence.Configurations;

/// <summary>What the content import has already brought in, by its key (ADR 0119).</summary>
internal sealed class ImportedContentConfiguration : IEntityTypeConfiguration<ImportedContent>
{
    public void Configure(EntityTypeBuilder<ImportedContent> builder)
    {
        builder.ToTable("ImportedContent");
        builder.HasKey(c => c.Key);
        builder.Property(c => c.Key).HasMaxLength(ImportedContent.KeyMaxLength);
    }
}
